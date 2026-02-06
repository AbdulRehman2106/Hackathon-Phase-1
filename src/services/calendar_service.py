"""Calendar view service for monthly task visualization."""
import calendar
from datetime import datetime, timedelta
from typing import List, Dict
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt

console = Console()


class CalendarService:
    """Render monthly calendar with tasks."""

    @staticmethod
    def display_calendar(tasks: List, view_type: str = "monthly") -> None:
        """Display calendar with menu to choose view."""
        if view_type == "monthly":
            CalendarService.render_monthly_calendar(tasks)
        elif view_type == "week":
            CalendarService.render_week_view(tasks)
        elif view_type == "agenda":
            CalendarService.render_agenda_view(tasks)
        elif view_type == "heatmap":
            CalendarService.render_heatmap(tasks)
        else:
            CalendarService.render_monthly_calendar(tasks)

    @staticmethod
    def show_calendar_menu(tasks: List) -> None:
        """Show calendar with view selection menu."""
        while True:
            console.print("\n[bold cyan]╔══════════════════════════════════════════╗[/bold cyan]")
            console.print("[bold cyan]║[/bold cyan]        [bold yellow]📅 CALENDAR VIEW 📅[/bold yellow]        [bold cyan]║[/bold cyan]")
            console.print("[bold cyan]╚══════════════════════════════════════════╝[/bold cyan]\n")

            console.print("  [bold]1.[/bold] Monthly View")
            console.print("  [bold]2.[/bold] Week View")
            console.print("  [bold]3.[/bold] Agenda View (Upcoming)")
            console.print("  [bold]4.[/bold] Activity Heatmap")
            console.print("  [bold]0.[/bold] Back\n")

            choice = Prompt.ask("Select", choices=["0", "1", "2", "3", "4"], default="1")

            if choice == "0":
                break
            elif choice == "1":
                CalendarService.render_monthly_calendar(tasks)
            elif choice == "2":
                CalendarService.render_week_view(tasks)
            elif choice == "3":
                CalendarService.render_agenda_view(tasks)
            elif choice == "4":
                CalendarService.render_heatmap(tasks)

            console.print("\n[bold]Press Enter to continue...[/bold]")
            input()

    @staticmethod
    def render_monthly_calendar(tasks: List, year: int = None, month: int = None) -> None:
        """Render beautiful calendar view for a specific month."""
        console = Console()

        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month

        # Get calendar
        cal = calendar.monthcalendar(year, month)
        month_name = calendar.month_name[month]

        # Create tasks lookup by date
        tasks_by_date = {}
        for task in tasks:
            if task.due_date:
                date_key = task.due_date.date()
                if date_key.year == year and date_key.month == month:
                    if date_key not in tasks_by_date:
                        tasks_by_date[date_key] = []
                    tasks_by_date[date_key].append(task)

        # Create table
        table = Table(title=f"{month_name} {year}", show_header=True, header_style="bold cyan")

        # Add day columns
        for day in ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']:
            table.add_column(day, width=12, justify="center")

        today = datetime.now().date()

        # Add weeks
        for week in cal:
            row_cells = []

            for day in week:
                if day == 0:
                    row_cells.append("")
                else:
                    date = datetime(year, month, day).date()
                    cell_text = Text()

                    # Day number
                    if date == today:
                        cell_text.append(f"{day:2d}", style="bold yellow on blue")
                    else:
                        cell_text.append(f"{day:2d}", style="bold")

                    # Task indicators
                    if date in tasks_by_date:
                        task_count = len(tasks_by_date[date])
                        completed = sum(1 for t in tasks_by_date[date] if t.is_completed)
                        pending = task_count - completed

                        cell_text.append("\n")

                        if completed > 0:
                            cell_text.append(f"✓{completed}", style="green")
                        if pending > 0:
                            if completed > 0:
                                cell_text.append(" ")
                            cell_text.append(f"○{pending}", style="red")

                    row_cells.append(cell_text)

            table.add_row(*row_cells)

        console.print(table)

        # Legend
        console.print("\n[bold]Legend:[/bold]")
        console.print("  [yellow on blue]Today[/yellow on blue]")
        console.print("  [green]✓n[/green] = n completed tasks")
        console.print("  [red]○n[/red] = n pending tasks")

    @staticmethod
    def get_tasks_for_date(tasks: List, date: datetime) -> List:
        """Get all tasks for a specific date."""
        target_date = date.date()
        return [t for t in tasks if t.due_date and t.due_date.date() == target_date]

    @staticmethod
    def render_week_view(tasks: List, start_date: datetime = None) -> None:
        """Render week view with daily task breakdown."""
        console = Console()

        if start_date is None:
            # Start from Monday of current week
            today = datetime.now()
            start_date = today - timedelta(days=today.weekday())

        table = Table(title="Week View", show_header=True, header_style="bold magenta")
        table.add_column("Day", width=12)
        table.add_column("Date", width=12)
        table.add_column("Tasks", min_width=40)

        for i in range(7):
            current_date = start_date + timedelta(days=i)
            day_name = current_date.strftime("%A")
            date_str = current_date.strftime("%Y-%m-%d")

            # Get tasks for this day
            day_tasks = CalendarService.get_tasks_for_date(tasks, current_date)

            if day_tasks:
                task_text = Text()
                for j, task in enumerate(day_tasks[:5]):  # Limit 5 per day
                    if task.is_completed:
                        task_text.append(f"✓ ", style="green")
                    else:
                        task_text.append(f"○ ", style="red")

                    task_text.append(f"{task.description[:30]}", style="white")

                    if j < len(day_tasks) - 1:
                        task_text.append("\n")

                if len(day_tasks) > 5:
                    task_text.append(f"\n... and {len(day_tasks) - 5} more")

                table.add_row(day_name, date_str, task_text)
            else:
                table.add_row(day_name, date_str, "[dim]No tasks[/dim]")

        console.print(table)

    @staticmethod
    def get_upcoming_tasks(tasks: List, days: int = 7) -> List:
        """Get tasks due in the next N days."""
        today = datetime.now()
        end_date = today + timedelta(days=days)

        upcoming = [
            t for t in tasks
            if t.due_date and today <= t.due_date <= end_date and not t.is_completed
        ]

        upcoming.sort(key=lambda t: t.due_date)
        return upcoming

    @staticmethod
    def render_agenda_view(tasks: List, days: int = 7) -> None:
        """Render agenda view showing upcoming tasks."""
        console = Console()

        upcoming = CalendarService.get_upcoming_tasks(tasks, days)

        if not upcoming:
            console.print("[yellow]No upcoming tasks in the next {} days.[/yellow]".format(days))
            return

        table = Table(title=f"Agenda (Next {days} Days)", show_header=True)
        table.add_column("Date", width=12)
        table.add_column("Priority", width=10)
        table.add_column("Task", min_width=30)
        table.add_column("Category", width=12)

        for task in upcoming:
            days_until = (task.due_date.date() - datetime.now().date()).days

            if days_until == 0:
                date_str = "[bold yellow]Today[/bold yellow]"
            elif days_until == 1:
                date_str = "[bold cyan]Tomorrow[/bold cyan]"
            else:
                date_str = task.due_date.strftime("%Y-%m-%d")

            p_color = {"High": "red", "Medium": "yellow", "Low": "blue"}.get(task.priority.value, "white")
            priority = f"[{p_color}]{task.priority.value}[/{p_color}]"

            table.add_row(
                date_str,
                priority,
                task.description,
                task.category
            )

        console.print(table)

    @staticmethod
    def get_overdue_tasks(tasks: List) -> List:
        """Get all overdue tasks."""
        today = datetime.now()
        overdue = [
            t for t in tasks
            if t.due_date and t.due_date < today and not t.is_completed
        ]
        overdue.sort(key=lambda t: t.due_date)
        return overdue

    @staticmethod
    def render_heatmap(tasks: List, weeks: int = 12) -> None:
        """Render activity heatmap showing task completion patterns."""
        console = Console()

        # Calculate date range
        today = datetime.now()
        start_date = today - timedelta(weeks=weeks)

        # Create grid
        table = Table(title=f"Activity Heatmap (Last {weeks} Weeks)", show_header=True)
        table.add_column("Week", width=8)

        # Add day columns
        for day in ['M', 'T', 'W', 'T', 'F', 'S', 'S']:
            table.add_column(day, width=5, justify="center")

        # Group tasks by date
        completed_by_date = {}
        for task in tasks:
            if task.is_completed:
                date_key = task.created_at.date()
                completed_by_date[date_key] = completed_by_date.get(date_key, 0) + 1

        # Create heatmap
        current_date = start_date - timedelta(days=start_date.weekday())  # Start from Monday

        for week_num in range(weeks):
            week_cells = [f"W{week_num + 1}"]

            for day in range(7):
                date = current_date + timedelta(days=day)
                count = completed_by_date.get(date.date(), 0)

                # Color intensity based on count
                if count == 0:
                    cell = "[dim]·[/dim]"
                elif count <= 2:
                    cell = "[green]▪[/green]"
                elif count <= 5:
                    cell = "[yellow]■[/yellow]"
                else:
                    cell = "[red]◼[/red]"

                week_cells.append(cell)

            table.add_row(*week_cells)
            current_date += timedelta(days=7)

        console.print(table)
        console.print("\n[dim]· = 0   [green]▪[/green] = 1-2   [yellow]■[/yellow] = 3-5   [red]◼[/red] = 6+[/dim]")
