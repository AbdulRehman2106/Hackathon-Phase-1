"""Habit tracking service for building streaks and routines."""
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class Habit:
    """Habit model."""
    id: int
    name: str
    description: str
    frequency: str  # daily, weekly
    target_days: List[int] = field(default_factory=list)  # For weekly: [0-6] for Mon-Sun
    completion_log: Dict[str, bool] = field(default_factory=dict)  # date_string: True/False
    created_at: datetime = field(default_factory=datetime.now)
    current_streak: int = 0
    longest_streak: int = 0

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return Habit(**data)


class HabitService:
    """Manage habits and track completion streaks."""

    def __init__(self, storage_path: str = "data/habits.json"):
        self._habits: List[Habit] = []
        self._storage_path = storage_path
        self._next_id = 1
        self._load()

    def _load(self):
        """Load habits from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._habits = [Habit.from_dict(h) for h in data.get('habits', [])]
                    self._next_id = data.get('next_id', 1)
            except:
                self._habits = []

    def _save(self):
        """Save habits to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'habits': [h.to_dict() for h in self._habits],
                'next_id': self._next_id
            }
            json.dump(data, f, indent=2)

    def create_habit(self, name: str, description: str, frequency: str = "daily", target_days: List[int] = None) -> Habit:
        """Create a new habit."""
        habit = Habit(
            id=self._next_id,
            name=name,
            description=description,
            frequency=frequency,
            target_days=target_days or []
        )

        self._habits.append(habit)
        self._next_id += 1
        self._save()

        return habit

    def get_habit(self, habit_id: int) -> Optional[Habit]:
        """Get habit by ID."""
        return next((h for h in self._habits if h.id == habit_id), None)

    def list_habits(self) -> List[Habit]:
        """List all habits."""
        return self._habits

    def delete_habit(self, habit_id: int) -> bool:
        """Delete a habit."""
        habit = self.get_habit(habit_id)
        if habit:
            self._habits.remove(habit)
            self._save()
            return True
        return False

    def mark_completed(self, habit_id: int, date: datetime = None) -> bool:
        """Mark habit as completed for a date."""
        habit = self.get_habit(habit_id)
        if not habit:
            return False

        if date is None:
            date = datetime.now()

        date_key = date.strftime('%Y-%m-%d')
        habit.completion_log[date_key] = True

        # Update streaks
        self._update_streaks(habit)

        self._save()
        return True

    def mark_skipped(self, habit_id: int, date: datetime = None) -> bool:
        """Mark habit as skipped for a date."""
        habit = self.get_habit(habit_id)
        if not habit:
            return False

        if date is None:
            date = datetime.now()

        date_key = date.strftime('%Y-%m-%d')
        habit.completion_log[date_key] = False

        # Update streaks
        self._update_streaks(habit)

        self._save()
        return True

    def _update_streaks(self, habit: Habit):
        """Calculate and update habit streaks."""
        if not habit.completion_log:
            habit.current_streak = 0
            return

        # Sort dates
        dates = sorted(habit.completion_log.keys(), reverse=True)

        # Calculate current streak
        today = datetime.now().date()
        current_streak = 0

        for date_str in dates:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()

            # Check if this is the expected date
            expected_date = today - timedelta(days=current_streak)

            if habit.frequency == 'daily':
                if date == expected_date and habit.completion_log[date_str]:
                    current_streak += 1
                else:
                    break
            elif habit.frequency == 'weekly':
                # Check if date is in target days
                if date.weekday() in habit.target_days:
                    if date == expected_date and habit.completion_log[date_str]:
                        current_streak += 1
                    else:
                        break

        habit.current_streak = current_streak

        # Update longest streak
        if current_streak > habit.longest_streak:
            habit.longest_streak = current_streak

    def get_completion_rate(self, habit_id: int, days: int = 30) -> float:
        """Get completion rate for last N days."""
        habit = self.get_habit(habit_id)
        if not habit:
            return 0.0

        today = datetime.now().date()
        start_date = today - timedelta(days=days)

        completed = 0
        total = 0

        for i in range(days):
            check_date = start_date + timedelta(days=i)
            date_key = check_date.strftime('%Y-%m-%d')

            # Check if this date should be counted
            if habit.frequency == 'daily':
                total += 1
                if habit.completion_log.get(date_key, False):
                    completed += 1
            elif habit.frequency == 'weekly':
                if check_date.weekday() in habit.target_days:
                    total += 1
                    if habit.completion_log.get(date_key, False):
                        completed += 1

        return (completed / total * 100) if total > 0 else 0.0

    def get_today_habits(self) -> List[Dict]:
        """Get habits due today with their completion status."""
        today = datetime.now()
        today_key = today.strftime('%Y-%m-%d')
        today_habits = []

        for habit in self._habits:
            should_check = False

            if habit.frequency == 'daily':
                should_check = True
            elif habit.frequency == 'weekly':
                if today.weekday() in habit.target_days:
                    should_check = True

            if should_check:
                is_completed = habit.completion_log.get(today_key, False)
                today_habits.append({
                    'habit': habit,
                    'is_completed': is_completed,
                    'streak': habit.current_streak
                })

        return today_habits

    def get_habit_calendar(self, habit_id: int, days: int = 30) -> Dict:
        """Get habit completion calendar for last N days."""
        habit = self.get_habit(habit_id)
        if not habit:
            return {}

        today = datetime.now().date()
        start_date = today - timedelta(days=days)

        calendar_data = {}

        for i in range(days):
            check_date = start_date + timedelta(days=i)
            date_key = check_date.strftime('%Y-%m-%d')

            # Determine if this day should be tracked
            should_track = False
            if habit.frequency == 'daily':
                should_track = True
            elif habit.frequency == 'weekly':
                if check_date.weekday() in habit.target_days:
                    should_track = True

            if should_track:
                calendar_data[date_key] = habit.completion_log.get(date_key, None)

        return calendar_data

    def get_statistics(self, habit_id: int) -> Dict:
        """Get detailed statistics for a habit."""
        habit = self.get_habit(habit_id)
        if not habit:
            return {}

        total_completions = sum(1 for v in habit.completion_log.values() if v)
        total_tracked = len(habit.completion_log)

        return {
            'name': habit.name,
            'current_streak': habit.current_streak,
            'longest_streak': habit.longest_streak,
            'total_completions': total_completions,
            'total_tracked_days': total_tracked,
            'completion_rate_7d': self.get_completion_rate(habit_id, 7),
            'completion_rate_30d': self.get_completion_rate(habit_id, 30),
            'completion_rate_all': (total_completions / total_tracked * 100) if total_tracked > 0 else 0
        }

    def get_leaderboard(self) -> List[Dict]:
        """Get habits ranked by current streak."""
        leaderboard = []

        for habit in self._habits:
            leaderboard.append({
                'habit': habit,
                'streak': habit.current_streak,
                'completion_rate': self.get_completion_rate(habit.id, 30)
            })

        leaderboard.sort(key=lambda x: x['streak'], reverse=True)
        return leaderboard
