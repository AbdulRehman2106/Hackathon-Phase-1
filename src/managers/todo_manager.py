"""Enhanced TodoManager with Phase 1 enterprise features."""
from typing import List, Optional
import json
import os
from datetime import datetime
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models.task import Task, Priority
from managers.backup_manager import BackupManager
from services.recurring_service import RecurringService

class TodoManager:
    """Manages business logic with enterprise features."""

    def __init__(self, storage_path: str = "data/tasks.json"):
        self._tasks: List[Task] = []
        self._next_id: int = 1
        self._storage_path = storage_path
        self.backup_manager = BackupManager()
        self._load()
        self._process_recurring()

    def _save(self, auto_backup: bool = True):
        """Save tasks to JSON with optional auto-backup."""
        if auto_backup and os.path.exists(self._storage_path):
            try:
                self.backup_manager.create_backup(self._storage_path, "auto")
            except:
                pass

        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, "w") as f:
            json.dump([t.to_dict() for t in self._tasks], f, indent=4)

    def _load(self):
        """Load tasks from JSON."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, "r") as f:
                    data = json.load(f)
                    self._tasks = [Task.from_dict(d) for d in data]
                    if self._tasks:
                        self._next_id = max(t.id for t in self._tasks) + 1
            except (json.JSONDecodeError, KeyError, ValueError):
                self._tasks = []

    def _process_recurring(self):
        """Process recurring tasks on startup."""
        new_tasks = RecurringService.process_recurring_tasks(self._tasks, self._next_id)
        if new_tasks:
            self._tasks.extend(new_tasks)
            self._next_id += len(new_tasks)
            self._save(auto_backup=False)

    def add_task(self, description: str, priority: Priority = Priority.MEDIUM,
                 category: str = "General", due_date: Optional[datetime] = None,
                 tags: List[str] = None, recurring: str = None) -> Task:
        """Create and add a new task."""
        if not description.strip():
            raise ValueError("Task description cannot be empty.")

        task = Task(
            id=self._next_id,
            description=description.strip(),
            priority=priority,
            category=category,
            due_date=due_date,
            tags=tags or [],
            recurring_pattern=recurring
        )
        self._tasks.append(task)
        self._next_id += 1
        self._save()
        return task

    def get_all_tasks(self, sort_by: str = "id", filter_category: str = None,
                     filter_tags: List[str] = None) -> List[Task]:
        """Retrieve all tasks with optional filtering and sorting."""
        tasks = self._tasks

        # Apply filters
        if filter_category:
            tasks = [t for t in tasks if t.category == filter_category]
        if filter_tags:
            tasks = [t for t in tasks if any(tag in t.tags for tag in filter_tags)]

        # Apply sorting
        if sort_by == "priority":
            order = {Priority.HIGH: 0, Priority.MEDIUM: 1, Priority.LOW: 2}
            return sorted(tasks, key=lambda t: order.get(t.priority, 1))
        elif sort_by == "due_date":
            return sorted(tasks, key=lambda t: t.due_date or datetime.max)
        elif sort_by == "created":
            return sorted(tasks, key=lambda t: t.created_at, reverse=True)

        return tasks

    def find_tasks(self, query: str) -> List[Task]:
        """Find tasks matching search query."""
        query = query.lower()
        return [t for t in self._tasks if query in t.description.lower()
                or query in t.category.lower()
                or any(query in tag.lower() for tag in t.tags)]

    def get_stats(self):
        """Get task statistics."""
        total = len(self._tasks)
        completed = sum(1 for t in self._tasks if t.is_completed)
        pending = total - completed
        percent = (completed / total * 100) if total > 0 else 0

        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "percent": percent
        }

    def toggle_task(self, task_id: int) -> bool:
        """Toggle task completion status."""
        for task in self._tasks:
            if task.id == task_id:
                task.is_completed = not task.is_completed
                task.updated_at = datetime.now()
                self._save()
                return True
        return False

    def update_task(self, task_id: int, **kwargs) -> bool:
        """Update task fields."""
        for task in self._tasks:
            if task.id == task_id:
                for key, value in kwargs.items():
                    if hasattr(task, key) and value is not None:
                        setattr(task, key, value)
                task.updated_at = datetime.now()
                self._save()
                return True
        return False

    def delete_task(self, task_id: int) -> bool:
        """Delete a task."""
        for i, task in enumerate(self._tasks):
            if task.id == task_id:
                self._tasks.pop(i)
                self._save()
                return True
        return False

    def clear_completed(self) -> int:
        """Remove all completed tasks."""
        initial = len(self._tasks)
        self._tasks = [t for t in self._tasks if not t.is_completed]
        removed = initial - len(self._tasks)
        if removed > 0:
            self._save()
        return removed

    def add_subtask(self, task_id: int, subtask: str) -> bool:
        """Add subtask to a task."""
        for task in self._tasks:
            if task.id == task_id:
                task.subtasks.append(subtask)
                self._save()
                return True
        return False

    def add_time_to_task(self, task_id: int, seconds: int) -> bool:
        """Add time tracking to task."""
        for task in self._tasks:
            if task.id == task_id:
                task.time_spent += seconds
                self._save()
                return True
        return False

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        """Get specific task by ID."""
        return next((t for t in self._tasks if t.id == task_id), None)
