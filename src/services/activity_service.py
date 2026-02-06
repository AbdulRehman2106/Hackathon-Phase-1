"""Activity feed service for tracking team actions."""
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field
from collections import Counter


@dataclass
class Activity:
    """Activity event model."""
    id: int
    user_id: str
    action_type: str  # created, completed, updated, commented, assigned, mentioned
    entity_type: str  # task, comment, workspace, habit
    entity_id: int
    details: Dict = field(default_factory=dict)
    workspace_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return Activity(**data)


class ActivityService:
    """Track and display team activity feed."""

    def __init__(self, storage_path: str = "data/activity.json"):
        self._activities: List[Activity] = []
        self._storage_path = storage_path
        self._next_id = 1
        self._load()

    def _load(self):
        """Load activities from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._activities = [Activity.from_dict(a) for a in data.get('activities', [])]
                    self._next_id = data.get('next_id', 1)
            except:
                self._activities = []

    def _save(self):
        """Save activities to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'activities': [a.to_dict() for a in self._activities],
                'next_id': self._next_id
            }
            json.dump(data, f, indent=2)

    def log_activity(self, user_id: str, action_type: str, entity_type: str,
                    entity_id: int, details: Dict = None, workspace_id: str = None) -> Activity:
        """Log a new activity."""
        activity = Activity(
            id=self._next_id,
            user_id=user_id,
            action_type=action_type,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details or {},
            workspace_id=workspace_id
        )

        self._activities.append(activity)
        self._next_id += 1
        self._save()

        return activity

    def get_feed(self, workspace_id: str = None, limit: int = 50) -> List[Activity]:
        """Get activity feed."""
        activities = self._activities

        if workspace_id:
            activities = [a for a in activities if a.workspace_id == workspace_id]

        # Sort by most recent first
        activities.sort(key=lambda a: a.created_at, reverse=True)

        return activities[:limit]

    def get_user_activity(self, user_id: str, limit: int = 20) -> List[Activity]:
        """Get activities for specific user."""
        user_activities = [a for a in self._activities if a.user_id == user_id]
        user_activities.sort(key=lambda a: a.created_at, reverse=True)
        return user_activities[:limit]

    def get_recent_activity(self, hours: int = 24, workspace_id: str = None) -> List[Activity]:
        """Get recent activities within time window."""
        cutoff = datetime.now() - timedelta(hours=hours)

        activities = [a for a in self._activities if a.created_at >= cutoff]

        if workspace_id:
            activities = [a for a in activities if a.workspace_id == workspace_id]

        activities.sort(key=lambda a: a.created_at, reverse=True)
        return activities

    def get_task_history(self, task_id: int) -> List[Activity]:
        """Get all activities related to a task."""
        history = [
            a for a in self._activities
            if a.entity_type == 'task' and a.entity_id == task_id
        ]

        history.sort(key=lambda a: a.created_at)
        return history

    def get_statistics(self, workspace_id: str = None, days: int = 7) -> Dict:
        """Get activity statistics."""
        cutoff = datetime.now() - timedelta(days=days)
        activities = [a for a in self._activities if a.created_at >= cutoff]

        if workspace_id:
            activities = [a for a in activities if a.workspace_id == workspace_id]

        # Count by action type
        action_counts = Counter(a.action_type for a in activities)

        # Count by user
        user_counts = Counter(a.user_id for a in activities)

        # Most active users
        top_users = user_counts.most_common(5)

        return {
            'total_activities': len(activities),
            'by_action': dict(action_counts),
            'by_user': dict(user_counts),
            'top_users': top_users,
            'period_days': days
        }

    def get_trending_tasks(self, limit: int = 5) -> List[Dict]:
        """Get most active tasks."""
        # Count activities per task
        task_activities = [a for a in self._activities if a.entity_type == 'task']
        task_counts = Counter(a.entity_id for a in task_activities)

        trending = task_counts.most_common(limit)

        return [
            {'task_id': task_id, 'activity_count': count}
            for task_id, count in trending
        ]

    def format_activity(self, activity: Activity) -> str:
        """Format activity for display."""
        user = activity.user_id
        action = activity.action_type
        entity = activity.entity_type

        templates = {
            ('task', 'created'): f"{user} created a task",
            ('task', 'completed'): f"{user} completed a task",
            ('task', 'updated'): f"{user} updated a task",
            ('task', 'deleted'): f"{user} deleted a task",
            ('task', 'assigned'): f"{user} assigned a task to {activity.details.get('assigned_to', 'someone')}",
            ('comment', 'created'): f"{user} commented on a task",
            ('comment', 'deleted'): f"{user} deleted a comment",
            ('workspace', 'created'): f"{user} created the workspace",
            ('workspace', 'joined'): f"{user} joined the workspace",
            ('workspace', 'left'): f"{user} left the workspace",
            ('habit', 'completed'): f"{user} completed a habit",
            ('habit', 'created'): f"{user} created a habit",
        }

        key = (entity, action)
        message = templates.get(key, f"{user} {action} {entity}")

        # Add details if available
        if activity.details.get('task_name'):
            message += f": {activity.details['task_name']}"

        return message

    def get_team_pulse(self, workspace_id: str = None, hours: int = 24) -> Dict:
        """Get team activity pulse."""
        recent = self.get_recent_activity(hours, workspace_id)

        return {
            'active_users': len(set(a.user_id for a in recent)),
            'total_actions': len(recent),
            'tasks_created': len([a for a in recent if a.action_type == 'created' and a.entity_type == 'task']),
            'tasks_completed': len([a for a in recent if a.action_type == 'completed']),
            'comments_added': len([a for a in recent if a.entity_type == 'comment']),
            'hours': hours
        }

    def delete_old_activities(self, days: int = 90) -> int:
        """Delete activities older than N days."""
        cutoff = datetime.now() - timedelta(days=days)
        old_count = len(self._activities)

        self._activities = [a for a in self._activities if a.created_at >= cutoff]

        deleted = old_count - len(self._activities)

        if deleted > 0:
            self._save()

        return deleted

    def export_timeline(self, task_id: int) -> List[Dict]:
        """Export task timeline with formatted events."""
        history = self.get_task_history(task_id)

        timeline = []
        for activity in history:
            timeline.append({
                'timestamp': activity.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'user': activity.user_id,
                'action': activity.action_type,
                'message': self.format_activity(activity),
                'details': activity.details
            })

        return timeline

    def get_leaderboard(self, workspace_id: str = None, days: int = 7) -> List[Dict]:
        """Get user activity leaderboard."""
        cutoff = datetime.now() - timedelta(days=days)
        activities = [a for a in self._activities if a.created_at >= cutoff]

        if workspace_id:
            activities = [a for a in activities if a.workspace_id == workspace_id]

        # Count by user and action type
        user_stats = {}

        for activity in activities:
            user = activity.user_id
            if user not in user_stats:
                user_stats[user] = {
                    'total': 0,
                    'tasks_created': 0,
                    'tasks_completed': 0,
                    'comments': 0
                }

            user_stats[user]['total'] += 1

            if activity.entity_type == 'task' and activity.action_type == 'created':
                user_stats[user]['tasks_created'] += 1
            elif activity.entity_type == 'task' and activity.action_type == 'completed':
                user_stats[user]['tasks_completed'] += 1
            elif activity.entity_type == 'comment':
                user_stats[user]['comments'] += 1

        # Convert to leaderboard format
        leaderboard = [
            {
                'user': user,
                **stats,
                'score': stats['total']
            }
            for user, stats in user_stats.items()
        ]

        leaderboard.sort(key=lambda x: x['score'], reverse=True)

        return leaderboard
