"""Import service for Trello, Jira, and other task management tools."""
import json
import csv
from typing import List, Dict, Optional
from datetime import datetime
from models.task import Priority


class ImportService:
    """Import tasks from external platforms."""

    @staticmethod
    def import_from_trello_json(file_path: str, task_manager) -> Dict:
        """
        Import tasks from Trello JSON export.

        Trello Export Format:
        - Export board as JSON
        - Contains cards, lists, labels
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                trello_data = json.load(f)

            imported_tasks = []

            # Extract cards (tasks)
            cards = trello_data.get('cards', [])

            for card in cards:
                # Skip archived cards
                if card.get('closed', False):
                    continue

                description = card.get('name', 'Untitled')

                # Map Trello labels to categories
                category = 'General'
                labels = card.get('labels', [])
                if labels:
                    category = labels[0].get('name', 'General')

                # Parse due date
                due_date = None
                if card.get('due'):
                    try:
                        due_date = datetime.fromisoformat(card['due'].replace('Z', '+00:00'))
                    except:
                        pass

                # Determine priority from card position or labels
                priority = Priority.MEDIUM
                if any('urgent' in label.get('name', '').lower() for label in labels):
                    priority = Priority.HIGH
                elif any('low' in label.get('name', '').lower() for label in labels):
                    priority = Priority.LOW

                # Create task
                task = task_manager.add_task(
                    description=description,
                    priority=priority,
                    category=category,
                    due_date=due_date
                )

                # Add notes from description
                if card.get('desc'):
                    task_manager.update_task(task.id, notes=card['desc'])

                imported_tasks.append(task)

            return {
                'success': True,
                'imported': len(imported_tasks),
                'tasks': imported_tasks
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    @staticmethod
    def import_from_jira_csv(file_path: str, task_manager) -> Dict:
        """
        Import tasks from Jira CSV export.

        Jira CSV columns: Issue Key, Summary, Status, Priority, Created, etc.
        """
        try:
            imported_tasks = []

            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                for row in reader:
                    # Skip completed tasks if needed
                    status = row.get('Status', '').lower()
                    is_completed = status in ['done', 'closed', 'resolved']

                    description = row.get('Summary', 'Untitled')
                    category = row.get('Issue Type', 'General')

                    # Map Jira priority
                    jira_priority = row.get('Priority', 'Medium').lower()
                    priority_map = {
                        'highest': Priority.HIGH,
                        'high': Priority.HIGH,
                        'medium': Priority.MEDIUM,
                        'low': Priority.LOW,
                        'lowest': Priority.LOW
                    }
                    priority = priority_map.get(jira_priority, Priority.MEDIUM)

                    # Parse due date
                    due_date = None
                    if row.get('Due Date'):
                        try:
                            due_date = datetime.strptime(row['Due Date'], '%Y-%m-%d')
                        except:
                            pass

                    # Create task
                    task = task_manager.add_task(
                        description=description,
                        priority=priority,
                        category=category,
                        due_date=due_date
                    )

                    if is_completed:
                        task_manager.toggle_task(task.id)

                    # Add description as notes
                    if row.get('Description'):
                        task_manager.update_task(task.id, notes=row['Description'])

                    imported_tasks.append(task)

            return {
                'success': True,
                'imported': len(imported_tasks),
                'tasks': imported_tasks
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    @staticmethod
    def import_from_csv(file_path: str, task_manager) -> Dict:
        """
        Import tasks from generic CSV.

        Expected columns: description, priority, category, due_date, status
        """
        try:
            imported_tasks = []

            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                for row in reader:
                    description = row.get('description', row.get('Description', 'Untitled'))

                    # Parse priority
                    priority_str = row.get('priority', row.get('Priority', 'Medium')).capitalize()
                    try:
                        priority = Priority[priority_str.upper()]
                    except:
                        priority = Priority.MEDIUM

                    category = row.get('category', row.get('Category', 'General'))

                    # Parse due date
                    due_date = None
                    due_str = row.get('due_date', row.get('Due Date', ''))
                    if due_str:
                        try:
                            due_date = datetime.strptime(due_str, '%Y-%m-%d')
                        except:
                            pass

                    # Create task
                    task = task_manager.add_task(
                        description=description,
                        priority=priority,
                        category=category,
                        due_date=due_date
                    )

                    # Check if completed
                    status = row.get('status', row.get('Status', '')).lower()
                    if status in ['completed', 'done', 'finished']:
                        task_manager.toggle_task(task.id)

                    imported_tasks.append(task)

            return {
                'success': True,
                'imported': len(imported_tasks),
                'tasks': imported_tasks
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    @staticmethod
    def import_from_json(file_path: str, task_manager) -> Dict:
        """Import tasks from JSON export (any format)."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            imported_tasks = []

            # Handle different JSON formats
            tasks_data = data.get('tasks', data.get('items', [data] if isinstance(data, dict) else data))

            for item in tasks_data:
                description = item.get('description', item.get('title', item.get('name', 'Untitled')))

                # Parse priority
                priority_str = item.get('priority', 'Medium')
                try:
                    priority = Priority[priority_str.upper()]
                except:
                    priority = Priority.MEDIUM

                category = item.get('category', item.get('type', 'General'))

                # Parse due date
                due_date = None
                due_str = item.get('due_date', item.get('dueDate', ''))
                if due_str:
                    try:
                        due_date = datetime.fromisoformat(due_str.replace('Z', '+00:00'))
                    except:
                        pass

                # Create task
                task = task_manager.add_task(
                    description=description,
                    priority=priority,
                    category=category,
                    due_date=due_date
                )

                # Add tags
                if item.get('tags'):
                    task.tags = item['tags']
                    task_manager._save()

                imported_tasks.append(task)

            return {
                'success': True,
                'imported': len(imported_tasks),
                'tasks': imported_tasks
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    @staticmethod
    def get_supported_formats() -> List[str]:
        """Get list of supported import formats."""
        return [
            'Trello JSON export',
            'Jira CSV export',
            'Generic CSV (description, priority, category, due_date)',
            'JSON (any standard format)',
            'Todo CLI export'
        ]

    @staticmethod
    def validate_import_file(file_path: str, format_type: str) -> Dict:
        """Validate import file before importing."""
        if not os.path.exists(file_path):
            return {'valid': False, 'error': 'File not found'}

        try:
            if format_type == 'json':
                with open(file_path, 'r') as f:
                    json.load(f)
                return {'valid': True, 'format': 'JSON'}

            elif format_type == 'csv':
                with open(file_path, 'r') as f:
                    reader = csv.DictReader(f)
                    headers = reader.fieldnames
                    return {'valid': True, 'format': 'CSV', 'columns': headers}

            return {'valid': True}

        except Exception as e:
            return {'valid': False, 'error': str(e)}
