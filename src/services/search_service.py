"""Advanced filtering and search service."""
from typing import List, Callable
from datetime import datetime
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models.task import Task, Priority

class SearchService:
    """Advanced task filtering."""

    @staticmethod
    def filter_by_criteria(tasks: List[Task], **criteria) -> List[Task]:
        """Filter tasks by multiple criteria."""
        result = tasks

        # Filter by priority
        if 'priority' in criteria and criteria['priority']:
            result = [t for t in result if t.priority.value == criteria['priority']]

        # Filter by category
        if 'category' in criteria and criteria['category']:
            result = [t for t in result if t.category == criteria['category']]

        # Filter by completion status
        if 'completed' in criteria and criteria['completed'] is not None:
            result = [t for t in result if t.is_completed == criteria['completed']]

        # Filter by tags
        if 'tags' in criteria and criteria['tags']:
            tag_list = criteria['tags'] if isinstance(criteria['tags'], list) else [criteria['tags']]
            result = [t for t in result if any(tag in t.tags for tag in tag_list)]

        # Filter by overdue
        if 'overdue' in criteria and criteria['overdue']:
            now = datetime.now()
            result = [t for t in result if t.due_date and t.due_date < now and not t.is_completed]

        # Filter by due today
        if 'due_today' in criteria and criteria['due_today']:
            today = datetime.now().date()
            result = [t for t in result if t.due_date and t.due_date.date() == today]

        return result

    @staticmethod
    def search_advanced(tasks: List[Task], query: str, fields: List[str] = None) -> List[Task]:
        """Search across multiple fields."""
        if not fields:
            fields = ['description', 'category', 'tags', 'notes']

        query = query.lower()
        results = []

        for task in tasks:
            for field in fields:
                value = getattr(task, field, None)
                if value:
                    if isinstance(value, str) and query in value.lower():
                        results.append(task)
                        break
                    elif isinstance(value, list) and any(query in str(v).lower() for v in value):
                        results.append(task)
                        break

        return results

    @staticmethod
    def get_preset_filters() -> dict:
        """Get predefined filter presets."""
        return {
            "urgent": {"priority": "High", "completed": False},
            "today": {"due_today": True, "completed": False},
            "overdue": {"overdue": True},
            "work": {"category": "Work", "completed": False},
            "personal": {"category": "Personal", "completed": False}
        }
