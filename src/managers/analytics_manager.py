"""Analytics and productivity tracking system."""
from datetime import datetime, timedelta
from typing import List, Dict, Any
from collections import defaultdict
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models.task import Task

class AnalyticsManager:
    """Track and analyze task completion patterns."""

    def __init__(self, tasks: List[Task]):
        self.tasks = tasks

    def get_completion_rate(self) -> float:
        """Calculate overall completion percentage."""
        if not self.tasks:
            return 0.0
        completed = sum(1 for t in self.tasks if t.is_completed)
        return (completed / len(self.tasks)) * 100

    def get_daily_stats(self, days: int = 7) -> Dict[str, int]:
        """Get task completion stats for last N days."""
        today = datetime.now().date()
        stats = defaultdict(int)

        for task in self.tasks:
            if task.is_completed and task.updated_at:
                task_date = task.updated_at.date()
                days_ago = (today - task_date).days
                if days_ago < days:
                    date_str = task_date.strftime("%Y-%m-%d")
                    stats[date_str] += 1

        return dict(stats)

    def get_category_breakdown(self) -> Dict[str, Dict[str, int]]:
        """Breakdown by category."""
        breakdown = defaultdict(lambda: {"total": 0, "completed": 0})

        for task in self.tasks:
            breakdown[task.category]["total"] += 1
            if task.is_completed:
                breakdown[task.category]["completed"] += 1

        return dict(breakdown)

    def get_priority_distribution(self) -> Dict[str, int]:
        """Count tasks by priority."""
        dist = defaultdict(int)
        for task in self.tasks:
            dist[task.priority.value] += 1
        return dict(dist)

    def get_productivity_score(self) -> int:
        """Calculate productivity score (0-100)."""
        if not self.tasks:
            return 0

        score = 0
        # Completion rate (40 points)
        score += self.get_completion_rate() * 0.4

        # Recent activity (30 points)
        recent = sum(1 for t in self.tasks if t.is_completed and t.updated_at
                    and (datetime.now() - t.updated_at).days <= 7)
        if self.tasks:
            score += (recent / len(self.tasks)) * 30

        # On-time completion (30 points)
        on_time = sum(1 for t in self.tasks if t.is_completed and t.due_date
                     and t.updated_at and t.updated_at <= t.due_date)
        completed = sum(1 for t in self.tasks if t.is_completed)
        if completed > 0:
            score += (on_time / completed) * 30

        return int(score)

    def get_time_tracking_summary(self) -> Dict[str, Any]:
        """Summarize time spent on tasks."""
        total_time = sum(t.time_spent for t in self.tasks)
        avg_time = total_time / len(self.tasks) if self.tasks else 0

        return {
            "total_seconds": total_time,
            "total_hours": total_time / 3600,
            "avg_per_task_mins": avg_time / 60,
            "tracked_tasks": sum(1 for t in self.tasks if t.time_spent > 0)
        }
