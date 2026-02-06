"""Reward shop system for redeeming points."""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class Reward:
    """Reward item in shop."""
    id: str
    name: str
    description: str
    icon: str
    cost: int
    category: str  # cosmetic, power-up, unlock, special
    effect: Optional[Dict] = None

    def to_dict(self):
        return asdict(self)


@dataclass
class Purchase:
    """Purchase record."""
    id: int
    user_id: str
    reward_id: str
    cost: int
    purchased_at: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        data = asdict(self)
        data['purchased_at'] = self.purchased_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['purchased_at'] = datetime.fromisoformat(data['purchased_at'])
        return Purchase(**data)


class RewardService:
    """Manage reward shop and purchases."""

    # Reward catalog
    REWARDS = {
        # Cosmetic rewards
        'title_master': Reward(
            id='title_master',
            name='Custom Title: Master',
            description='Unlock "Master" title',
            icon='👑',
            cost=500,
            category='cosmetic',
            effect={'title': 'Master'}
        ),
        'title_champion': Reward(
            id='title_champion',
            name='Custom Title: Champion',
            description='Unlock "Champion" title',
            icon='🏆',
            cost=1000,
            category='cosmetic',
            effect={'title': 'Champion'}
        ),
        'title_legend': Reward(
            id='title_legend',
            name='Custom Title: Legend',
            description='Unlock "Legend" title',
            icon='⭐',
            cost=2000,
            category='cosmetic',
            effect={'title': 'Legend'}
        ),

        # Power-ups
        'xp_boost_2x': Reward(
            id='xp_boost_2x',
            name='2x XP Boost (1 day)',
            description='Double XP for 24 hours',
            icon='⚡',
            cost=300,
            category='power-up',
            effect={'xp_multiplier': 2.0, 'duration_hours': 24}
        ),
        'xp_boost_3x': Reward(
            id='xp_boost_3x',
            name='3x XP Boost (1 day)',
            description='Triple XP for 24 hours',
            icon='🔥',
            cost=600,
            category='power-up',
            effect={'xp_multiplier': 3.0, 'duration_hours': 24}
        ),
        'auto_complete': Reward(
            id='auto_complete',
            name='Auto-Complete Token',
            description='Instantly complete 1 task',
            icon='✨',
            cost=200,
            category='power-up',
            effect={'auto_complete': 1}
        ),

        # Unlocks
        'theme_ocean': Reward(
            id='theme_ocean',
            name='Ocean Theme',
            description='Unlock exclusive Ocean theme',
            icon='🌊',
            cost=400,
            category='unlock',
            effect={'theme': 'ocean'}
        ),
        'theme_matrix': Reward(
            id='theme_matrix',
            name='Matrix Theme',
            description='Unlock exclusive Matrix theme',
            icon='💻',
            cost=400,
            category='unlock',
            effect={'theme': 'matrix'}
        ),
        'workspace_limit': Reward(
            id='workspace_limit',
            name='+5 Workspace Slots',
            description='Increase workspace limit',
            icon='🏢',
            cost=800,
            category='unlock',
            effect={'workspace_slots': 5}
        ),

        # Special
        'badge_mystery': Reward(
            id='badge_mystery',
            name='Mystery Badge',
            description='Random exclusive badge',
            icon='🎁',
            cost=1000,
            category='special',
            effect={'mystery_badge': True}
        ),
        'skip_challenge': Reward(
            id='skip_challenge',
            name='Challenge Skip',
            description='Skip current daily challenge',
            icon='⏭️',
            cost=150,
            category='special',
            effect={'skip_challenge': True}
        ),
        'revive_streak': Reward(
            id='revive_streak',
            name='Streak Revive',
            description='Restore lost habit streak',
            icon='💊',
            cost=500,
            category='special',
            effect={'revive_streak': True}
        ),
    }

    def __init__(self, storage_path: str = "data/rewards.json"):
        self._purchases: List[Purchase] = []
        self._user_points: Dict[str, int] = {}
        self._storage_path = storage_path
        self._next_purchase_id = 1
        self._load()

    def _load(self):
        """Load purchases from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._purchases = [Purchase.from_dict(p) for p in data.get('purchases', [])]
                    self._user_points = data.get('user_points', {})
                    self._next_purchase_id = data.get('next_purchase_id', 1)
            except:
                self._purchases = []
                self._user_points = {}

    def _save(self):
        """Save purchases to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'purchases': [p.to_dict() for p in self._purchases],
                'user_points': self._user_points,
                'next_purchase_id': self._next_purchase_id
            }
            json.dump(data, f, indent=2)

    def get_user_points(self, user_id: str) -> int:
        """Get user's current points (from XP)."""
        # Points = Total XP earned
        return self._user_points.get(user_id, 0)

    def update_user_points(self, user_id: str, points: int):
        """Update user points balance."""
        self._user_points[user_id] = points
        self._save()

    def purchase_reward(self, user_id: str, reward_id: str) -> Dict:
        """Purchase a reward."""
        if reward_id not in self.REWARDS:
            return {'success': False, 'message': 'Reward not found'}

        reward = self.REWARDS[reward_id]

        # Check if user has enough points
        user_points = self.get_user_points(user_id)
        if user_points < reward.cost:
            return {
                'success': False,
                'message': f'Not enough points. Need {reward.cost}, have {user_points}'
            }

        # Deduct points
        self._user_points[user_id] = user_points - reward.cost

        # Create purchase record
        purchase = Purchase(
            id=self._next_purchase_id,
            user_id=user_id,
            reward_id=reward_id,
            cost=reward.cost
        )

        self._purchases.append(purchase)
        self._next_purchase_id += 1
        self._save()

        return {
            'success': True,
            'reward': reward,
            'remaining_points': self._user_points[user_id],
            'effect': reward.effect
        }

    def get_user_purchases(self, user_id: str) -> List[Dict]:
        """Get user's purchase history."""
        user_purchases = [p for p in self._purchases if p.user_id == user_id]
        user_purchases.sort(key=lambda p: p.purchased_at, reverse=True)

        purchases_with_rewards = []
        for purchase in user_purchases:
            reward = self.REWARDS.get(purchase.reward_id)
            if reward:
                purchases_with_rewards.append({
                    'purchase': purchase,
                    'reward': reward
                })

        return purchases_with_rewards

    def get_owned_rewards(self, user_id: str, category: str = None) -> List[Reward]:
        """Get rewards user owns."""
        user_purchases = [p for p in self._purchases if p.user_id == user_id]
        reward_ids = [p.reward_id for p in user_purchases]

        owned = []
        for reward_id in reward_ids:
            reward = self.REWARDS.get(reward_id)
            if reward:
                if category is None or reward.category == category:
                    owned.append(reward)

        return owned

    def has_reward(self, user_id: str, reward_id: str) -> bool:
        """Check if user owns a reward."""
        return any(p.user_id == user_id and p.reward_id == reward_id for p in self._purchases)

    def get_shop_catalog(self, category: str = None) -> Dict:
        """Get shop catalog organized by category."""
        catalog = {}

        for reward in self.REWARDS.values():
            if category and reward.category != category:
                continue

            cat = reward.category
            if cat not in catalog:
                catalog[cat] = []

            catalog[cat].append(reward)

        return catalog

    def get_available_rewards(self, user_id: str, category: str = None) -> List[Reward]:
        """Get rewards user hasn't purchased yet."""
        owned_ids = [p.reward_id for p in self._purchases if p.user_id == user_id]

        available = []
        for reward_id, reward in self.REWARDS.items():
            if reward_id not in owned_ids:
                if category is None or reward.category == category:
                    available.append(reward)

        return available

    def get_affordable_rewards(self, user_id: str) -> List[Reward]:
        """Get rewards user can currently afford."""
        user_points = self.get_user_points(user_id)
        available = self.get_available_rewards(user_id)

        affordable = [r for r in available if r.cost <= user_points]
        affordable.sort(key=lambda r: r.cost, reverse=True)

        return affordable

    def get_statistics(self, user_id: str) -> Dict:
        """Get purchase statistics."""
        user_purchases = [p for p in self._purchases if p.user_id == user_id]

        if not user_purchases:
            return {
                'total_purchases': 0,
                'total_spent': 0,
                'by_category': {}
            }

        total_spent = sum(p.cost for p in user_purchases)

        # Count by category
        by_category = {}
        for purchase in user_purchases:
            reward = self.REWARDS.get(purchase.reward_id)
            if reward:
                cat = reward.category
                by_category[cat] = by_category.get(cat, 0) + 1

        return {
            'total_purchases': len(user_purchases),
            'total_spent': total_spent,
            'by_category': by_category,
            'current_points': self.get_user_points(user_id)
        }

    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Get spending leaderboard."""
        user_spending = {}

        for purchase in self._purchases:
            user_id = purchase.user_id
            user_spending[user_id] = user_spending.get(user_id, 0) + purchase.cost

        leaderboard = []
        for user_id, total_spent in user_spending.items():
            purchase_count = len([p for p in self._purchases if p.user_id == user_id])

            leaderboard.append({
                'user_id': user_id,
                'total_spent': total_spent,
                'purchases': purchase_count
            })

        leaderboard.sort(key=lambda x: x['total_spent'], reverse=True)

        return leaderboard[:limit]
