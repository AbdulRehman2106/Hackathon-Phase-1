"""Recurring tasks automation service."""
from datetime import datetime, timedelta
from typing import List, Optional
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models.task import Task, Priority

class RecurringService:
    """Manage recurring task generation."""

    @staticmethod
    def should_regenerate(task: Task) -> bool:
        """Check if recurring task needs regeneration."""
        if not task.recurring_pattern or not task.is_completed:
            return False

        if not task.last_recurrence:
            return True

        now = datetime.now()
        delta = now - task.last_recurrence

        pattern = task.recurring_pattern.lower()
        if pattern == "daily" and delta.days >= 1:
            return True
        elif pattern == "weekly" and delta.days >= 7:
            return True
        elif pattern == "monthly" and delta.days >= 30:
            return True

        return False

    @staticmethod
    def create_next_instance(task: Task, next_id: int) -> Optional[Task]:
        """Create next instance of recurring task."""
        if not task.recurring_pattern:
            return None

        pattern = task.recurring_pattern.lower()
        new_due_date = None

        if task.due_date:
            if pattern == "daily":
                new_due_date = task.due_date + timedelta(days=1)
            elif pattern == "weekly":
                new_due_date = task.due_date + timedelta(weeks=1)
            elif pattern == "monthly":
                new_due_date = task.due_date + timedelta(days=30)

        new_task = Task(
            id=next_id,
            description=task.description,
            priority=task.priority,
            category=task.category,
            due_date=new_due_date,
            recurring_pattern=task.recurring_pattern,
            last_recurrence=datetime.now(),
            tags=task.tags.copy(),
            notes=task.notes,
            owner_id=task.owner_id,
            project_id=task.project_id
        )

        return new_task

    @staticmethod
    def process_recurring_tasks(tasks: List[Task], next_id: int) -> List[Task]:
        """Process all recurring tasks and generate new instances."""
        new_tasks = []

        for task in tasks:
            if RecurringService.should_regenerate(task):
                new_task = RecurringService.create_next_instance(task, next_id)
                if new_task:
                    new_tasks.append(new_task)
                    next_id += 1
                    # Mark original as last occurred
                    task.last_recurrence = datetime.now()

        return new_tasks
