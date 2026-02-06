"""Comment and mention service for task discussions."""
import json
import os
import re
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class Comment:
    """Task comment model."""
    id: int
    task_id: int
    user_id: str
    content: str
    mentions: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    edited_at: Optional[datetime] = None
    is_edited: bool = False

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        data['edited_at'] = self.edited_at.isoformat() if self.edited_at else None
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['edited_at'] = datetime.fromisoformat(data['edited_at']) if data.get('edited_at') else None
        return Comment(**data)


@dataclass
class Notification:
    """Mention notification model."""
    id: int
    user_id: str
    comment_id: int
    task_id: int
    from_user: str
    message: str
    is_read: bool = False
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return Notification(**data)


class CommentService:
    """Manage task comments and @mentions."""

    def __init__(self, storage_path: str = "data/comments.json"):
        self._comments: List[Comment] = []
        self._notifications: List[Notification] = []
        self._storage_path = storage_path
        self._next_comment_id = 1
        self._next_notification_id = 1
        self._load()

    def _load(self):
        """Load comments from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._comments = [Comment.from_dict(c) for c in data.get('comments', [])]
                    self._notifications = [Notification.from_dict(n) for n in data.get('notifications', [])]
                    self._next_comment_id = data.get('next_comment_id', 1)
                    self._next_notification_id = data.get('next_notification_id', 1)
            except:
                self._comments = []
                self._notifications = []

    def _save(self):
        """Save comments to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'comments': [c.to_dict() for c in self._comments],
                'notifications': [n.to_dict() for n in self._notifications],
                'next_comment_id': self._next_comment_id,
                'next_notification_id': self._next_notification_id
            }
            json.dump(data, f, indent=2)

    def _extract_mentions(self, content: str) -> List[str]:
        """Extract @username mentions from content."""
        pattern = r'@(\w+)'
        mentions = re.findall(pattern, content)
        return list(set(mentions))  # Remove duplicates

    def add_comment(self, task_id: int, user_id: str, content: str) -> Comment:
        """Add comment to task."""
        mentions = self._extract_mentions(content)

        comment = Comment(
            id=self._next_comment_id,
            task_id=task_id,
            user_id=user_id,
            content=content,
            mentions=mentions
        )

        self._comments.append(comment)
        self._next_comment_id += 1

        # Create notifications for mentioned users
        for mentioned_user in mentions:
            if mentioned_user != user_id:  # Don't notify yourself
                self._create_notification(
                    user_id=mentioned_user,
                    comment_id=comment.id,
                    task_id=task_id,
                    from_user=user_id,
                    message=f"@{user_id} mentioned you in a comment"
                )

        self._save()
        return comment

    def _create_notification(self, user_id: str, comment_id: int, task_id: int, from_user: str, message: str):
        """Create mention notification."""
        notification = Notification(
            id=self._next_notification_id,
            user_id=user_id,
            comment_id=comment_id,
            task_id=task_id,
            from_user=from_user,
            message=message
        )

        self._notifications.append(notification)
        self._next_notification_id += 1

    def get_task_comments(self, task_id: int) -> List[Comment]:
        """Get all comments for a task."""
        comments = [c for c in self._comments if c.task_id == task_id]
        comments.sort(key=lambda c: c.created_at)
        return comments

    def get_comment(self, comment_id: int) -> Optional[Comment]:
        """Get comment by ID."""
        return next((c for c in self._comments if c.id == comment_id), None)

    def edit_comment(self, comment_id: int, user_id: str, new_content: str) -> bool:
        """Edit existing comment."""
        comment = self.get_comment(comment_id)
        if not comment or comment.user_id != user_id:
            return False

        comment.content = new_content
        comment.mentions = self._extract_mentions(new_content)
        comment.edited_at = datetime.now()
        comment.is_edited = True

        self._save()
        return True

    def delete_comment(self, comment_id: int, user_id: str) -> bool:
        """Delete comment (author only)."""
        comment = self.get_comment(comment_id)
        if not comment or comment.user_id != user_id:
            return False

        self._comments.remove(comment)

        # Remove related notifications
        self._notifications = [n for n in self._notifications if n.comment_id != comment_id]

        self._save()
        return True

    def get_user_notifications(self, user_id: str, unread_only: bool = False) -> List[Notification]:
        """Get notifications for user."""
        notifications = [n for n in self._notifications if n.user_id == user_id]

        if unread_only:
            notifications = [n for n in notifications if not n.is_read]

        notifications.sort(key=lambda n: n.created_at, reverse=True)
        return notifications

    def mark_notification_read(self, notification_id: int) -> bool:
        """Mark notification as read."""
        notification = next((n for n in self._notifications if n.id == notification_id), None)
        if not notification:
            return False

        notification.is_read = True
        self._save()
        return True

    def mark_all_read(self, user_id: str) -> int:
        """Mark all notifications as read for user."""
        count = 0
        for notification in self._notifications:
            if notification.user_id == user_id and not notification.is_read:
                notification.is_read = True
                count += 1

        if count > 0:
            self._save()

        return count

    def get_comment_count(self, task_id: int) -> int:
        """Get comment count for task."""
        return len([c for c in self._comments if c.task_id == task_id])

    def get_user_mentions(self, user_id: str) -> List[Dict]:
        """Get all comments where user was mentioned."""
        mentioned_in = []

        for comment in self._comments:
            if user_id in comment.mentions:
                mentioned_in.append({
                    'comment': comment,
                    'task_id': comment.task_id,
                    'from_user': comment.user_id,
                    'created_at': comment.created_at
                })

        mentioned_in.sort(key=lambda x: x['created_at'], reverse=True)
        return mentioned_in

    def search_comments(self, query: str, task_id: int = None) -> List[Comment]:
        """Search comments by content."""
        query_lower = query.lower()
        results = []

        for comment in self._comments:
            if task_id and comment.task_id != task_id:
                continue

            if query_lower in comment.content.lower():
                results.append(comment)

        results.sort(key=lambda c: c.created_at, reverse=True)
        return results

    def get_recent_activity(self, task_id: int, limit: int = 10) -> List[Dict]:
        """Get recent comment activity for task."""
        comments = self.get_task_comments(task_id)
        recent = comments[-limit:] if len(comments) > limit else comments
        recent.reverse()

        activity = []
        for comment in recent:
            activity.append({
                'type': 'comment',
                'user': comment.user_id,
                'content': comment.content,
                'timestamp': comment.created_at,
                'mentions': comment.mentions
            })

        return activity

    def get_statistics(self, user_id: str = None) -> Dict:
        """Get comment statistics."""
        if user_id:
            user_comments = [c for c in self._comments if c.user_id == user_id]
            user_mentions = len([c for c in self._comments if user_id in c.mentions])

            return {
                'total_comments': len(user_comments),
                'times_mentioned': user_mentions,
                'tasks_commented': len(set(c.task_id for c in user_comments))
            }
        else:
            return {
                'total_comments': len(self._comments),
                'total_notifications': len(self._notifications),
                'unique_commenters': len(set(c.user_id for c in self._comments))
            }

    def get_trending_discussions(self, limit: int = 5) -> List[Dict]:
        """Get tasks with most comments."""
        from collections import Counter

        task_comment_counts = Counter(c.task_id for c in self._comments)
        trending = task_comment_counts.most_common(limit)

        return [
            {'task_id': task_id, 'comment_count': count}
            for task_id, count in trending
        ]
