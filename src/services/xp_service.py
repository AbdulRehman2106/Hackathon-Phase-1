"""XP and leveling system for gamification."""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field
import math


@dataclass
class XPTransaction:
    """XP transaction record."""
    id: int
    user_id: str
    amount: int
    reason: str
    source: str  # task, habit, badge, challenge, bonus
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return XPTransaction(**data)


@dataclass
class UserLevel:
    """User level and XP data."""
    user_id: str
    total_xp: int = 0
    level: int = 1
    current_level_xp: int = 0
    title: str = "Novice"
    multiplier: float = 1.0

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(data):
        return UserLevel(**data)


class XPService:
    """Manage XP earning and leveling."""

    # XP rewards
    XP_REWARDS = {
        'task_complete_low': 10,
        'task_complete_medium': 25,
        'task_complete_high': 50,
        'task_complete_overdue': 100,
        'task_early': 35,
        'habit_complete': 15,
        'habit_streak_bonus': 5,  # per day in streak
        'comment_add': 5,
        'assignment_complete': 30,
        'badge_earn': 50,
        'challenge_complete': 100,
        'daily_login': 10,
    }

    # Level titles
    LEVEL_TITLES = {
        1: "Novice",
        5: "Apprentice",
        10: "Skilled",
        15: "Expert",
        20: "Master",
        25: "Grand Master",
        30: "Legend",
        40: "Champion",
        50: "Elite",
        75: "Hero",
        100: "Legendary"
    }

    def __init__(self, storage_path: str = "data/xp.json"):
        self._transactions: List[XPTransaction] = []
        self._user_levels: Dict[str, UserLevel] = {}
        self._storage_path = storage_path
        self._next_transaction_id = 1
        self._load()

    def _load(self):
        """Load XP data from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._transactions = [XPTransaction.from_dict(t) for t in data.get('transactions', [])]
                    self._user_levels = {
                        uid: UserLevel.from_dict(lvl)
                        for uid, lvl in data.get('user_levels', {}).items()
                    }
                    self._next_transaction_id = data.get('next_transaction_id', 1)
            except:
                self._transactions = []
                self._user_levels = {}

    def _save(self):
        """Save XP data to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'transactions': [t.to_dict() for t in self._transactions],
                'user_levels': {
                    uid: lvl.to_dict()
                    for uid, lvl in self._user_levels.items()
                },
                'next_transaction_id': self._next_transaction_id
            }
            json.dump(data, f, indent=2)

    def award_xp(self, user_id: str, amount: int, reason: str, source: str = "task") -> Dict:
        """Award XP to user and check for level up."""
        # Apply multiplier
        if user_id in self._user_levels:
            amount = int(amount * self._user_levels[user_id].multiplier)

        # Create transaction
        transaction = XPTransaction(
            id=self._next_transaction_id,
            user_id=user_id,
            amount=amount,
            reason=reason,
            source=source
        )

        self._transactions.append(transaction)
        self._next_transaction_id += 1

        # Update user level
        if user_id not in self._user_levels:
            self._user_levels[user_id] = UserLevel(user_id=user_id)

        user_level = self._user_levels[user_id]
        old_level = user_level.level

        user_level.total_xp += amount
        user_level.current_level_xp += amount

        # Check for level up
        level_ups = []
        while user_level.current_level_xp >= self._xp_for_next_level(user_level.level):
            xp_needed = self._xp_for_next_level(user_level.level)
            user_level.current_level_xp -= xp_needed
            user_level.level += 1

            # Update title
            user_level.title = self._get_title_for_level(user_level.level)

            # Update multiplier (every 10 levels)
            if user_level.level % 10 == 0:
                user_level.multiplier += 0.1

            level_ups.append(user_level.level)

        self._save()

        return {
            'xp_earned': amount,
            'total_xp': user_level.total_xp,
            'level': user_level.level,
            'leveled_up': len(level_ups) > 0,
            'new_levels': level_ups,
            'title': user_level.title
        }

    def _xp_for_next_level(self, current_level: int) -> int:
        """Calculate XP needed for next level (exponential curve)."""
        # Formula: 100 * level^1.5
        return int(100 * math.pow(current_level, 1.5))

    def _get_title_for_level(self, level: int) -> str:
        """Get title for level."""
        # Find highest title <= level
        applicable_titles = {lvl: title for lvl, title in self.LEVEL_TITLES.items() if lvl <= level}
        if applicable_titles:
            highest_level = max(applicable_titles.keys())
            return applicable_titles[highest_level]
        return "Novice"

    def get_user_level(self, user_id: str) -> UserLevel:
        """Get user's current level data."""
        if user_id not in self._user_levels:
            self._user_levels[user_id] = UserLevel(user_id=user_id)
            self._save()

        return self._user_levels[user_id]

    def get_level_progress(self, user_id: str) -> Dict:
        """Get progress to next level."""
        user_level = self.get_user_level(user_id)

        xp_needed = self._xp_for_next_level(user_level.level)
        progress_percentage = (user_level.current_level_xp / xp_needed * 100) if xp_needed > 0 else 0

        return {
            'current_level': user_level.level,
            'current_xp': user_level.current_level_xp,
            'xp_for_next': xp_needed,
            'progress_percentage': progress_percentage,
            'total_xp': user_level.total_xp,
            'title': user_level.title,
            'multiplier': user_level.multiplier
        }

    def get_xp_history(self, user_id: str, limit: int = 20) -> List[XPTransaction]:
        """Get recent XP transactions."""
        user_transactions = [t for t in self._transactions if t.user_id == user_id]
        user_transactions.sort(key=lambda t: t.created_at, reverse=True)
        return user_transactions[:limit]

    def get_xp_by_source(self, user_id: str) -> Dict:
        """Get XP breakdown by source."""
        user_transactions = [t for t in self._transactions if t.user_id == user_id]

        by_source = {}
        for transaction in user_transactions:
            source = transaction.source
            by_source[source] = by_source.get(source, 0) + transaction.amount

        return by_source

    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Get XP leaderboard."""
        leaderboard = []

        for user_id, user_level in self._user_levels.items():
            leaderboard.append({
                'user_id': user_id,
                'level': user_level.level,
                'total_xp': user_level.total_xp,
                'title': user_level.title
            })

        leaderboard.sort(key=lambda x: (x['level'], x['total_xp']), reverse=True)

        return leaderboard[:limit]

    def calculate_task_xp(self, priority: str, is_overdue: bool = False, is_early: bool = False) -> int:
        """Calculate XP for task completion."""
        base_xp = self.XP_REWARDS.get(f'task_complete_{priority.lower()}', 25)

        if is_overdue:
            base_xp = self.XP_REWARDS['task_complete_overdue']
        elif is_early:
            base_xp = self.XP_REWARDS['task_early']

        return base_xp

    def get_statistics(self, user_id: str) -> Dict:
        """Get XP statistics for user."""
        user_transactions = [t for t in self._transactions if t.user_id == user_id]
        user_level = self.get_user_level(user_id)

        if not user_transactions:
            return {
                'total_transactions': 0,
                'total_xp': 0,
                'level': 1,
                'title': 'Novice'
            }

        # Calculate stats
        total_earned = sum(t.amount for t in user_transactions)
        avg_per_transaction = total_earned / len(user_transactions) if user_transactions else 0

        # XP by source
        by_source = self.get_xp_by_source(user_id)

        # Recent activity
        from datetime import timedelta
        week_ago = datetime.now() - timedelta(days=7)
        recent = [t for t in user_transactions if t.created_at >= week_ago]
        xp_this_week = sum(t.amount for t in recent)

        return {
            'total_transactions': len(user_transactions),
            'total_xp': user_level.total_xp,
            'level': user_level.level,
            'title': user_level.title,
            'multiplier': user_level.multiplier,
            'avg_per_transaction': avg_per_transaction,
            'by_source': by_source,
            'xp_this_week': xp_this_week
        }

    def get_next_milestones(self, user_id: str) -> List[Dict]:
        """Get upcoming level milestones with titles."""
        user_level = self.get_user_level(user_id)
        current = user_level.level

        milestones = []
        for level, title in sorted(self.LEVEL_TITLES.items()):
            if level > current:
                xp_needed = self._calculate_total_xp_for_level(level)
                xp_remaining = xp_needed - user_level.total_xp

                milestones.append({
                    'level': level,
                    'title': title,
                    'xp_needed': xp_needed,
                    'xp_remaining': xp_remaining
                })

                if len(milestones) >= 3:
                    break

        return milestones

    def _calculate_total_xp_for_level(self, target_level: int) -> int:
        """Calculate total XP needed to reach a level."""
        total = 0
        for level in range(1, target_level):
            total += self._xp_for_next_level(level)
        return total

    def grant_daily_bonus(self, user_id: str) -> Dict:
        """Grant daily login bonus."""
        return self.award_xp(
            user_id,
            self.XP_REWARDS['daily_login'],
            "Daily login bonus",
            "bonus"
        )

    def grant_streak_bonus(self, user_id: str, streak_days: int) -> Dict:
        """Grant habit streak bonus."""
        bonus_xp = self.XP_REWARDS['habit_streak_bonus'] * streak_days
        return self.award_xp(
            user_id,
            bonus_xp,
            f"{streak_days}-day streak bonus",
            "habit"
        )
