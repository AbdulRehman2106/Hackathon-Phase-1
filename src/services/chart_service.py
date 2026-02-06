"""Chart and visualization service for terminal-based charts."""
import plotext as plt
from typing import List, Dict
from datetime import datetime, timedelta
from collections import Counter


class ChartService:
    """Terminal-based chart rendering using plotext."""

    @staticmethod
    def render_gantt_chart(tasks: List, days_range: int = 14) -> None:
        """Render Gantt chart for tasks with due dates and dependencies."""
        plt.clear_figure()

        # Filter tasks with due dates
        scheduled_tasks = [t for t in tasks if t.due_date]

        if not scheduled_tasks:
            print("No tasks with due dates to display in Gantt chart.")
            return

        # Sort by due date
        scheduled_tasks.sort(key=lambda t: t.due_date)

        # Get date range
        today = datetime.now()
        start_date = today
        end_date = today + timedelta(days=days_range)

        # Prepare data
        task_names = []
        start_days = []
        durations = []
        colors = []

        for task in scheduled_tasks[:10]:  # Limit to 10 tasks for readability
            if task.due_date < end_date:
                task_names.append(f"#{task.id}: {task.description[:30]}")

                # Calculate start (assume 3 days before due date)
                task_start = max(task.created_at, start_date)
                days_from_start = (task_start.date() - start_date.date()).days
                duration = max((task.due_date.date() - task_start.date()).days, 1)

                start_days.append(days_from_start)
                durations.append(duration)

                # Color by status
                if task.is_completed:
                    colors.append('green')
                elif task.due_date < datetime.now():
                    colors.append('red')
                else:
                    colors.append('cyan')

        if not task_names:
            print("No tasks in the selected date range.")
            return

        # Create horizontal bar chart (Gantt style)
        plt.simple_bar(
            task_names,
            durations,
            orientation='horizontal',
            width=100,
            title="Task Timeline (Gantt Chart)"
        )

        plt.show()

    @staticmethod
    def render_burndown_chart(tasks: List, days: int = 30) -> None:
        """Render burndown chart showing task completion over time."""
        plt.clear_figure()

        if not tasks:
            print("No tasks available for burndown chart.")
            return

        # Get completed tasks
        completed_tasks = [t for t in tasks if t.is_completed]

        # Group by completion date (use created_at as proxy)
        today = datetime.now()
        start_date = today - timedelta(days=days)

        # Create daily counts
        date_range = [(start_date + timedelta(days=x)).date() for x in range(days + 1)]
        ideal_line = []
        actual_line = []

        total_tasks = len(tasks)
        completed_count = 0

        for i, date in enumerate(date_range):
            # Ideal: linear decrease
            ideal_remaining = total_tasks - (total_tasks * i / days)
            ideal_line.append(ideal_remaining)

            # Actual: count completions up to this date
            completed_by_date = sum(
                1 for t in completed_tasks
                if t.created_at.date() <= date
            )
            actual_remaining = total_tasks - completed_by_date
            actual_line.append(actual_remaining)

        # Plot
        plt.plot(date_range, ideal_line, label="Ideal", marker="braille")
        plt.plot(date_range, actual_line, label="Actual", marker="braille")

        plt.title(f"Burndown Chart (Last {days} Days)")
        plt.xlabel("Date")
        plt.ylabel("Tasks Remaining")

        plt.show()

    @staticmethod
    def render_category_pie_chart(tasks: List) -> None:
        """Render pie chart showing task distribution by category."""
        plt.clear_figure()

        if not tasks:
            print("No tasks available for pie chart.")
            return

        # Count by category
        categories = Counter(t.category for t in tasks)

        if not categories:
            print("No categories to display.")
            return

        # Prepare data
        labels = list(categories.keys())
        sizes = list(categories.values())

        # Create bar chart (plotext doesn't have native pie charts)
        plt.simple_bar(labels, sizes, title="Task Distribution by Category")
        plt.xlabel("Category")
        plt.ylabel("Count")

        plt.show()

    @staticmethod
    def render_priority_distribution(tasks: List) -> None:
        """Render bar chart showing priority distribution."""
        plt.clear_figure()

        if not tasks:
            print("No tasks available.")
            return

        # Count by priority
        priorities = Counter(t.priority.value for t in tasks)

        labels = ['High', 'Medium', 'Low']
        counts = [priorities.get(label, 0) for label in labels]

        plt.simple_bar(labels, counts, title="Task Distribution by Priority")
        plt.xlabel("Priority")
        plt.ylabel("Count")

        plt.show()

    @staticmethod
    def render_completion_trend(tasks: List, days: int = 30) -> None:
        """Render line chart showing completion trend over time."""
        plt.clear_figure()

        completed_tasks = [t for t in tasks if t.is_completed]

        if not completed_tasks:
            print("No completed tasks to show trend.")
            return

        # Group by date
        today = datetime.now()
        start_date = today - timedelta(days=days)

        date_range = [(start_date + timedelta(days=x)).date() for x in range(days + 1)]
        completion_counts = []

        for date in date_range:
            count = sum(
                1 for t in completed_tasks
                if t.created_at.date() == date
            )
            completion_counts.append(count)

        # Plot
        plt.plot(date_range, completion_counts, marker="braille")
        plt.title(f"Task Completion Trend (Last {days} Days)")
        plt.xlabel("Date")
        plt.ylabel("Tasks Completed")

        plt.show()

    @staticmethod
    def render_velocity_chart(tasks: List, weeks: int = 4) -> None:
        """Render velocity chart showing tasks completed per week."""
        plt.clear_figure()

        completed_tasks = [t for t in tasks if t.is_completed]

        if not completed_tasks:
            print("No completed tasks for velocity chart.")
            return

        # Group by week
        today = datetime.now()
        week_labels = []
        week_counts = []

        for week in range(weeks, 0, -1):
            week_start = today - timedelta(weeks=week)
            week_end = today - timedelta(weeks=week-1)

            count = sum(
                1 for t in completed_tasks
                if week_start <= t.created_at < week_end
            )

            week_labels.append(f"Week {weeks - week + 1}")
            week_counts.append(count)

        # Add current week
        week_start = today - timedelta(weeks=1)
        count = sum(
            1 for t in completed_tasks
            if week_start <= t.created_at
        )
        week_labels.append("This Week")
        week_counts.append(count)

        plt.simple_bar(week_labels, week_counts, title="Team Velocity (Tasks/Week)")
        plt.xlabel("Week")
        plt.ylabel("Tasks Completed")

        plt.show()
