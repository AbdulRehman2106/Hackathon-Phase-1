"""Achievement badge system for gamification."""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class Badge:
    """Badge definition."""
    id: str
    name: str
    description: str
    icon: str
    category: str  # milestone, streak, speed, social, expert
    requirement: Dict
    points: int
    rarity: str  # common, rare, epic, legendary

    def to_dict(self):
        return asdict(self)


@dataclass
class UserBadge:
    """User's earned badge."""
    badge_id: str
    user_id: str
    earned_at: datetime = field(default_factory=datetime.now)
    progress: int = 0

    def to_dict(self):
        data = asdict(self)
        data['earned_at'] = self.earned_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['earned_at'] = datetime.fromisoformat(data['earned_at'])
        return UserBadge(**data)


class BadgeService:
    """Manage achievement badges and unlocks."""

    # Badge definitions
    BADGES = {
        # Milestone Badges
        'first_task': Badge(
            id='first_task',
            name='First Step',
            description='Complete your first task',
            icon='🎯',
            category='milestone',
            requirement={'tasks_completed': 1},
            points=10,
            rarity='common'
        ),
        'task_master_10': Badge(
            id='task_master_10',
            name='Task Master',
            description='Complete 10 tasks',
            icon='⭐',
            category='milestone',
            requirement={'tasks_completed': 10},
            points=50,
            rarity='common'
        ),
        'task_master_50': Badge(
            id='task_master_50',
            name='Task Champion',
            description='Complete 50 tasks',
            icon='🏆',
            category='milestone',
            requirement={'tasks_completed': 50},
            points=200,
            rarity='rare'
        ),
        'task_master_100': Badge(
            id='task_master_100',
            name='Task Legend',
            description='Complete 100 tasks',
            icon='👑',
            category='milestone',
            requirement={'tasks_completed': 100},
            points=500,
            rarity='epic'
        ),
        'task_master_500': Badge(
            id='task_master_500',
            name='Productivity God',
            description='Complete 500 tasks',
            icon='💎',
            category='milestone',
            requirement={'tasks_completed': 500},
            points=2000,
            rarity='legendary'
        ),

        # Streak Badges
        'streak_7': Badge(
            id='streak_7',
            name='Week Warrior',
            description='7-day completion streak',
            icon='🔥',
            category='streak',
            requirement={'streak_days': 7},
            points=100,
            rarity='common'
        ),
        'streak_30': Badge(
            id='streak_30',
            name='Month Master',
            description='30-day completion streak',
            icon='🌟',
            category='streak',
            requirement={'streak_days': 30},
            points=500,
            rarity='rare'
        ),
        'streak_100': Badge(
            id='streak_100',
            name='Unstoppable',
            description='100-day completion streak',
            icon='⚡',
            category='streak',
            requirement={'streak_days': 100},
            points=2000,
            rarity='legendary'
        ),

        # Speed Badges
        'speed_demon': Badge(
            id='speed_demon',
            name='Speed Demon',
            description='Complete 10 tasks in one day',
            icon='💨',
            category='speed',
            requirement={'tasks_in_day': 10},
            points=150,
            rarity='rare'
        ),
        'lightning': Badge(
            id='lightning',
            name='Lightning Fast',
            description='Complete 20 tasks in one day',
            icon='⚡',
            category='speed',
            requirement={'tasks_in_day': 20},
            points=300,
            rarity='epic'
        ),

        # Social Badges
        'team_player': Badge(
            id='team_player',
            name='Team Player',
            description='Complete 10 assigned tasks',
            icon='🤝',
            category='social',
            requirement={'assigned_completed': 10},
            points=100,
            rarity='common'
        ),
        'mentor': Badge(
            id='mentor',
            name='Mentor',
            description='Assign 25 tasks to others',
            icon='👨‍🏫',
            category='social',
            requirement={'tasks_assigned': 25},
            points=200,
            rarity='rare'
        ),
        'communicator': Badge(
            id='communicator',
            name='Communicator',
            description='Add 50 comments',
            icon='💬',
            category='social',
            requirement={'comments_added': 50},
            points=150,
            rarity='common'
        ),

        # Expert Badges
        'priority_king': Badge(
            id='priority_king',
            name='Priority King',
            description='Complete 20 high-priority tasks',
            icon='🔴',
            category='expert',
            requirement={'high_priority_completed': 20},
            points=300,
            rarity='rare'
        ),
        'organizer': Badge(
            id='organizer',
            name='Master Organizer',
            description='Create 10 projects',
            icon='📁',
            category='expert',
            requirement={'projects_created': 10},
            points=200,
            rarity='rare'
        ),
        'early_bird': Badge(
            id='early_bird',
            name='Early Bird',
            description='Complete 10 tasks before due date',
            icon='🌅',
            category='expert',
            requirement={'early_completions': 10},
            points=250,
            rarity='rare'
        ),
    }

    def __init__(self, storage_path: str = "data/badges.json"):
        self._user_badges: List[UserBadge] = []
        self._storage_path = storage_path
        self._load()

    def _load(self):
        """Load user badges from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._user_badges = [UserBadge.from_dict(b) for b in data.get('user_badges', [])]
            except:
                self._user_badges = []

    def _save(self):
        """Save user badges to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'user_badges': [b.to_dict() for b in self._user_badges]
            }
            json.dump(data, f, indent=2)

    def check_and_award_badges(self, user_id: str, stats: Dict) -> List[Badge]:
        """Check user stats and award any earned badges."""
        newly_earned = []

        for badge_id, badge in self.BADGES.items():
            # Skip if already earned
            if self.has_badge(user_id, badge_id):
                continue

            # Check if requirements met
            if self._check_requirements(badge, stats):
                self._award_badge(user_id, badge_id)
                newly_earned.append(badge)

        return newly_earned

    def _check_requirements(self, badge: Badge, stats: Dict) -> bool:
        """Check if badge requirements are met."""
        for key, required_value in badge.requirement.items():
            if stats.get(key, 0) < required_value:
                return False
        return True

    def _award_badge(self, user_id: str, badge_id: str):
        """Award badge to user."""
        user_badge = UserBadge(
            badge_id=badge_id,
            user_id=user_id
        )
        self._user_badges.append(user_badge)
        self._save()

    def has_badge(self, user_id: str, badge_id: str) -> bool:
        """Check if user has badge."""
        return any(b.user_id == user_id and b.badge_id == badge_id for b in self._user_badges)

    def get_user_badges(self, user_id: str) -> List[Dict]:
        """Get all badges earned by user."""
        user_badge_ids = [b.badge_id for b in self._user_badges if b.user_id == user_id]

        badges_with_data = []
        for badge_id in user_badge_ids:
            if badge_id in self.BADGES:
                badge = self.BADGES[badge_id]
                earned_date = next(b.earned_at for b in self._user_badges
                                 if b.user_id == user_id and b.badge_id == badge_id)

                badges_with_data.append({
                    'badge': badge,
                    'earned_at': earned_date
                })

        # Sort by earned date
        badges_with_data.sort(key=lambda x: x['earned_at'], reverse=True)
        return badges_with_data

    def get_available_badges(self, user_id: str) -> List[Badge]:
        """Get badges user hasn't earned yet."""
        earned_ids = [b.badge_id for b in self._user_badges if b.user_id == user_id]

        available = []
        for badge_id, badge in self.BADGES.items():
            if badge_id not in earned_ids:
                available.append(badge)

        return available

    def get_badge_progress(self, user_id: str, badge_id: str, current_stats: Dict) -> Dict:
        """Get progress towards a badge."""
        if badge_id not in self.BADGES:
            return {}

        badge = self.BADGES[badge_id]

        # If already earned
        if self.has_badge(user_id, badge_id):
            return {
                'badge': badge,
                'completed': True,
                'progress': 100
            }

        # Calculate progress
        progress_items = []
        for key, required in badge.requirement.items():
            current = current_stats.get(key, 0)
            percentage = min(100, (current / required * 100) if required > 0 else 0)

            progress_items.append({
                'requirement': key,
                'current': current,
                'required': required,
                'percentage': percentage
            })

        overall_progress = sum(item['percentage'] for item in progress_items) / len(progress_items)

        return {
            'badge': badge,
            'completed': False,
            'progress': overall_progress,
            'items': progress_items
        }

    def get_user_statistics(self, user_id: str) -> Dict:
        """Get badge statistics for user."""
        earned = self.get_user_badges(user_id)
        available = self.get_available_badges(user_id)

        total_points = sum(self.BADGES[b['badge'].id].points for b in earned)

        # Count by rarity
        by_rarity = {}
        for item in earned:
            rarity = item['badge'].rarity
            by_rarity[rarity] = by_rarity.get(rarity, 0) + 1

        # Count by category
        by_category = {}
        for item in earned:
            category = item['badge'].category
            by_category[category] = by_category.get(category, 0) + 1

        return {
            'total_earned': len(earned),
            'total_available': len(self.BADGES),
            'completion_percentage': len(earned) / len(self.BADGES) * 100,
            'total_points': total_points,
            'by_rarity': by_rarity,
            'by_category': by_category
        }

    def get_next_badges(self, user_id: str, current_stats: Dict, limit: int = 5) -> List[Dict]:
        """Get next badges user is closest to earning."""
        available = self.get_available_badges(user_id)

        progress_list = []
        for badge in available:
            progress_data = self.get_badge_progress(user_id, badge.id, current_stats)
            if not progress_data['completed']:
                progress_list.append(progress_data)

        # Sort by progress
        progress_list.sort(key=lambda x: x['progress'], reverse=True)

        return progress_list[:limit]

    def get_all_badges_catalog(self) -> Dict:
        """Get complete badge catalog organized by category."""
        catalog = {}

        for badge in self.BADGES.values():
            category = badge.category
            if category not in catalog:
                catalog[category] = []
            catalog[category].append(badge)

        return catalog

    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Get badge leaderboard."""
        from collections import Counter

        # Count badges per user
        user_counts = Counter(b.user_id for b in self._user_badges)

        # Calculate points per user
        user_points = {}
        for user_badge in self._user_badges:
            user_id = user_badge.user_id
            badge = self.BADGES.get(user_badge.badge_id)
            if badge:
                user_points[user_id] = user_points.get(user_id, 0) + badge.points

        # Create leaderboard
        leaderboard = []
        for user_id in user_counts:
            leaderboard.append({
                'user_id': user_id,
                'badge_count': user_counts[user_id],
                'points': user_points.get(user_id, 0)
            })

        leaderboard.sort(key=lambda x: (x['points'], x['badge_count']), reverse=True)

        return leaderboard[:limit]
