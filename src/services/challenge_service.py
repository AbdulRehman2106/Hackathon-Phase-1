"""Daily challenges system for engagement."""
import json
import os
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class Challenge:
    """Daily challenge definition."""
    id: str
    title: str
    description: str
    difficulty: str  # easy, medium, hard
    xp_reward: int
    requirements: Dict
    expires_at: datetime

    def to_dict(self):
        data = asdict(self)
        data['expires_at'] = self.expires_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['expires_at'] = datetime.fromisoformat(data['expires_at'])
        return Challenge(**data)


@dataclass
class UserChallenge:
    """User's challenge progress."""
    challenge_id: str
    user_id: str
    progress: int = 0
    completed: bool = False
    completed_at: Optional[datetime] = None

    def to_dict(self):
        data = asdict(self)
        data['completed_at'] = self.completed_at.isoformat() if self.completed_at else None
        return data

    @staticmethod
    def from_dict(data):
        data['completed_at'] = datetime.fromisoformat(data['completed_at']) if data.get('completed_at') else None
        return UserChallenge(**data)


class ChallengeService:
    """Manage daily challenges."""

    # Challenge templates
    CHALLENGE_TEMPLATES = [
        # Easy challenges
        {
            'title': 'Morning Momentum',
            'description': 'Complete 3 tasks today',
            'difficulty': 'easy',
            'xp_reward': 50,
            'requirements': {'tasks_completed_today': 3}
        },
        {
            'title': 'Priority Focus',
            'description': 'Complete 2 high-priority tasks',
            'difficulty': 'easy',
            'xp_reward': 60,
            'requirements': {'high_priority_today': 2}
        },
        {
            'title': 'Habit Hero',
            'description': 'Complete 2 habits today',
            'difficulty': 'easy',
            'xp_reward': 40,
            'requirements': {'habits_completed_today': 2}
        },

        # Medium challenges
        {
            'title': 'Productivity Sprint',
            'description': 'Complete 7 tasks today',
            'difficulty': 'medium',
            'xp_reward': 100,
            'requirements': {'tasks_completed_today': 7}
        },
        {
            'title': 'Team Player',
            'description': 'Complete 3 assigned tasks',
            'difficulty': 'medium',
            'xp_reward': 90,
            'requirements': {'assigned_completed_today': 3}
        },
        {
            'title': 'Communicator',
            'description': 'Add 5 comments today',
            'difficulty': 'medium',
            'xp_reward': 80,
            'requirements': {'comments_today': 5}
        },

        # Hard challenges
        {
            'title': 'Power Hour',
            'description': 'Complete 10 tasks today',
            'difficulty': 'hard',
            'xp_reward': 200,
            'requirements': {'tasks_completed_today': 10}
        },
        {
            'title': 'Perfect Day',
            'description': 'Complete all tasks due today',
            'difficulty': 'hard',
            'xp_reward': 250,
            'requirements': {'all_due_today_completed': True}
        },
        {
            'title': 'Marathon',
            'description': 'Complete 5 tasks and 3 habits',
            'difficulty': 'hard',
            'xp_reward': 180,
            'requirements': {'tasks_completed_today': 5, 'habits_completed_today': 3}
        },
    ]

    def __init__(self, storage_path: str = "data/challenges.json"):
        self._active_challenges: List[Challenge] = []
        self._user_challenges: List[UserChallenge] = []
        self._storage_path = storage_path
        self._load()
        self._refresh_daily_challenges()

    def _load(self):
        """Load challenges from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._active_challenges = [Challenge.from_dict(c) for c in data.get('active_challenges', [])]
                    self._user_challenges = [UserChallenge.from_dict(u) for u in data.get('user_challenges', [])]
            except:
                self._active_challenges = []
                self._user_challenges = []

    def _save(self):
        """Save challenges to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'active_challenges': [c.to_dict() for c in self._active_challenges],
                'user_challenges': [u.to_dict() for u in self._user_challenges]
            }
            json.dump(data, f, indent=2)

    def _refresh_daily_challenges(self):
        """Generate new daily challenges if needed."""
        now = datetime.now()

        # Remove expired challenges
        self._active_challenges = [c for c in self._active_challenges if c.expires_at > now]

        # Generate if no active challenges
        if not self._active_challenges:
            # Pick 3 random challenges (1 easy, 1 medium, 1 hard)
            easy = random.choice([t for t in self.CHALLENGE_TEMPLATES if t['difficulty'] == 'easy'])
            medium = random.choice([t for t in self.CHALLENGE_TEMPLATES if t['difficulty'] == 'medium'])
            hard = random.choice([t for t in self.CHALLENGE_TEMPLATES if t['difficulty'] == 'hard'])

            # Set expiry to end of day
            expires = now.replace(hour=23, minute=59, second=59)

            for template in [easy, medium, hard]:
                challenge_id = f"{template['title'].lower().replace(' ', '_')}_{now.strftime('%Y%m%d')}"

                challenge = Challenge(
                    id=challenge_id,
                    title=template['title'],
                    description=template['description'],
                    difficulty=template['difficulty'],
                    xp_reward=template['xp_reward'],
                    requirements=template['requirements'],
                    expires_at=expires
                )

                self._active_challenges.append(challenge)

            self._save()

    def get_daily_challenges(self, user_id: str) -> List[Dict]:
        """Get today's challenges with progress."""
        self._refresh_daily_challenges()

        challenges_with_progress = []

        for challenge in self._active_challenges:
            # Get user progress
            user_challenge = next(
                (uc for uc in self._user_challenges
                 if uc.challenge_id == challenge.id and uc.user_id == user_id),
                None
            )

            if not user_challenge:
                user_challenge = UserChallenge(
                    challenge_id=challenge.id,
                    user_id=user_id
                )
                self._user_challenges.append(user_challenge)
                self._save()

            challenges_with_progress.append({
                'challenge': challenge,
                'progress': user_challenge.progress,
                'completed': user_challenge.completed
            })

        return challenges_with_progress

    def update_progress(self, user_id: str, stats: Dict) -> List[Dict]:
        """Update challenge progress based on user stats."""
        completed_challenges = []

        for challenge in self._active_challenges:
            user_challenge = next(
                (uc for uc in self._user_challenges
                 if uc.challenge_id == challenge.id and uc.user_id == user_id),
                None
            )

            if not user_challenge:
                continue

            if user_challenge.completed:
                continue

            # Check if completed
            if self._check_requirements(challenge.requirements, stats):
                user_challenge.completed = True
                user_challenge.completed_at = datetime.now()
                user_challenge.progress = 100

                completed_challenges.append({
                    'challenge': challenge,
                    'xp_reward': challenge.xp_reward
                })
            else:
                # Update progress
                progress = self._calculate_progress(challenge.requirements, stats)
                user_challenge.progress = progress

        if completed_challenges:
            self._save()

        return completed_challenges

    def _check_requirements(self, requirements: Dict, stats: Dict) -> bool:
        """Check if all requirements met."""
        for key, required in requirements.items():
            if isinstance(required, bool):
                if not stats.get(key, False):
                    return False
            else:
                if stats.get(key, 0) < required:
                    return False
        return True

    def _calculate_progress(self, requirements: Dict, stats: Dict) -> int:
        """Calculate completion percentage."""
        if not requirements:
            return 0

        progress_items = []
        for key, required in requirements.items():
            if isinstance(required, bool):
                progress_items.append(100 if stats.get(key, False) else 0)
            else:
                current = stats.get(key, 0)
                percentage = min(100, (current / required * 100) if required > 0 else 0)
                progress_items.append(percentage)

        return int(sum(progress_items) / len(progress_items))

    def get_statistics(self, user_id: str) -> Dict:
        """Get challenge statistics."""
        user_challenges = [uc for uc in self._user_challenges if uc.user_id == user_id]

        completed = [uc for uc in user_challenges if uc.completed]

        # Count by difficulty
        by_difficulty = {}
        for uc in completed:
            challenge = next((c for c in self._active_challenges if c.id == uc.challenge_id), None)
            if challenge:
                diff = challenge.difficulty
                by_difficulty[diff] = by_difficulty.get(diff, 0) + 1

        return {
            'total_completed': len(completed),
            'total_attempted': len(user_challenges),
            'completion_rate': (len(completed) / len(user_challenges) * 100) if user_challenges else 0,
            'by_difficulty': by_difficulty
        }

    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Get challenge completion leaderboard."""
        from collections import Counter

        user_counts = Counter(uc.user_id for uc in self._user_challenges if uc.completed)

        leaderboard = []
        for user_id, count in user_counts.most_common(limit):
            leaderboard.append({
                'user_id': user_id,
                'challenges_completed': count
            })

        return leaderboard
