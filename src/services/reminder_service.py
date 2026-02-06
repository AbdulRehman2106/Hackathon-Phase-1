"""Smart reminders and notifications service."""
from datetime import datetime, timedelta
from typing import List
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models.task import Task

console = Console()

class ReminderService:
    """Check and display task reminders."""

    @staticmethod
    def get_urgent_tasks(tasks: List[Task]) -> List[Task]:
        """Get tasks that need immediate attention."""
        now = datetime.now()
        urgent = []

        for task in tasks:
            if task.is_completed or not task.due_date:
                continue

            time_until = task.due_date - now

            # Overdue
            if time_until.total_seconds() < 0:
                urgent.append(("OVERDUE", task, time_until))
            # Due today
            elif time_until.days == 0:
                urgent.append(("TODAY", task, time_until))
            # Due tomorrow
            elif time_until.days == 1:
                urgent.append(("TOMORROW", task, time_until))

        return urgent

    @staticmethod
    def display_reminders(tasks: List[Task]):
        """Display reminder banner on startup."""
        urgent = ReminderService.get_urgent_tasks(tasks)

        if not urgent:
            return

        console.print()
        table = Table(title="🔔 Task Reminders", show_header=True, header_style="bold yellow")
        table.add_column("Status", style="dim", width=12)
        table.add_column("Priority", width=10)
        table.add_column("Task", min_width=30)
        table.add_column("Due Date", width=20)

        for status, task, time_diff in urgent:
            if status == "OVERDUE":
                status_text = "[bold red]OVERDUE[/bold red]"
                due_text = f"[bold red]{task.due_date.strftime('%Y-%m-%d %H:%M')}[/bold red]"
            elif status == "TODAY":
                status_text = "[bold yellow]DUE TODAY[/bold yellow]"
                due_text = f"[bold yellow]{task.due_date.strftime('%H:%M')}[/bold yellow]"
            else:
                status_text = "[yellow]TOMORROW[/yellow]"
                due_text = f"[yellow]{task.due_date.strftime('%Y-%m-%d')}[/yellow]"

            priority_colors = {"High": "red", "Medium": "yellow", "Low": "blue"}
            priority_color = priority_colors.get(task.priority.value, "white")

            table.add_row(
                status_text,
                f"[{priority_color}]{task.priority.value}[/{priority_color}]",
                task.description,
                due_text
            )

        console.print(table)
        console.print()

    @staticmethod
    def check_dependencies(task: Task, all_tasks: List[Task]) -> List[Task]:
        """Check if task dependencies are met."""
        if not task.dependencies:
            return []

        blocked_by = []
        for dep_id in task.dependencies:
            dep_task = next((t for t in all_tasks if t.id == dep_id), None)
            if dep_task and not dep_task.is_completed:
                blocked_by.append(dep_task)

        return blocked_by
