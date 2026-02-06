"""Export service for generating reports in multiple formats."""
import json
import os
from datetime import datetime
from typing import List
from jinja2 import Template
import markdown


class ExportService:
    """Export tasks and reports to various formats."""

    @staticmethod
    def export_to_markdown(tasks: List, filepath: str = "data/exports/tasks_report.md") -> bool:
        """Export tasks to Markdown format."""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            with open(filepath, 'w', encoding='utf-8') as f:
                # Header
                f.write(f"# Task Report\n\n")
                f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(f"**Total Tasks:** {len(tasks)}\n\n")

                # Statistics
                completed = sum(1 for t in tasks if t.is_completed)
                pending = len(tasks) - completed

                f.write("## Summary\n\n")
                f.write(f"- ✅ Completed: {completed}\n")
                f.write(f"- ⏳ Pending: {pending}\n")
                f.write(f"- 📊 Completion Rate: {(completed/len(tasks)*100 if tasks else 0):.1f}%\n\n")

                # Tasks by priority
                f.write("## Tasks by Priority\n\n")

                for priority in ['High', 'Medium', 'Low']:
                    priority_tasks = [t for t in tasks if t.priority.value == priority]

                    if priority_tasks:
                        f.write(f"### {priority} Priority\n\n")

                        for task in priority_tasks:
                            status = "✅" if task.is_completed else "⏳"
                            f.write(f"- {status} **#{task.id}** {task.description}\n")
                            f.write(f"  - Category: {task.category}\n")

                            if task.due_date:
                                f.write(f"  - Due: {task.due_date.strftime('%Y-%m-%d')}\n")
                            if task.tags:
                                f.write(f"  - Tags: {', '.join(task.tags)}\n")
                            if task.notes:
                                f.write(f"  - Notes: {task.notes}\n")

                            f.write("\n")

                # Tasks by category
                f.write("## Tasks by Category\n\n")

                categories = set(t.category for t in tasks)
                for category in sorted(categories):
                    cat_tasks = [t for t in tasks if t.category == category]
                    completed_cat = sum(1 for t in cat_tasks if t.is_completed)

                    f.write(f"### {category}\n\n")
                    f.write(f"**Progress:** {completed_cat}/{len(cat_tasks)} completed\n\n")

                    for task in cat_tasks:
                        status = "✅" if task.is_completed else "⏳"
                        f.write(f"- {status} {task.description}\n")

                    f.write("\n")

            return True

        except Exception as e:
            print(f"Error exporting to Markdown: {e}")
            return False

    @staticmethod
    def export_to_html(tasks: List, filepath: str = "data/exports/tasks_report.html") -> bool:
        """Export tasks to HTML format with styling."""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Task Report - {{ generated_date }}</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .stat-value {
            font-size: 36px;
            font-weight: bold;
            color: #667eea;
        }
        .stat-label {
            color: #666;
            font-size: 14px;
        }
        .section {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .task {
            padding: 15px;
            border-left: 4px solid #667eea;
            margin-bottom: 15px;
            background: #f9f9f9;
            border-radius: 5px;
        }
        .task.completed {
            border-left-color: #28a745;
            opacity: 0.7;
        }
        .task.high { border-left-color: #dc3545; }
        .task.medium { border-left-color: #ffc107; }
        .task.low { border-left-color: #17a2b8; }
        .priority-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
        }
        .priority-high { background: #dc3545; color: white; }
        .priority-medium { background: #ffc107; color: #333; }
        .priority-low { background: #17a2b8; color: white; }
        h2 { color: #667eea; }
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Task Report</h1>
        <p>Generated: {{ generated_date }}</p>
    </div>

    <div class="stats">
        <div class="stat-card">
            <div class="stat-value">{{ total_tasks }}</div>
            <div class="stat-label">Total Tasks</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{{ completed_tasks }}</div>
            <div class="stat-label">Completed</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{{ pending_tasks }}</div>
            <div class="stat-label">Pending</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{{ completion_rate }}%</div>
            <div class="stat-label">Completion Rate</div>
        </div>
    </div>

    {% for priority in ['High', 'Medium', 'Low'] %}
    {% set priority_tasks = tasks_by_priority[priority] %}
    {% if priority_tasks %}
    <div class="section">
        <h2>{{ priority }} Priority Tasks</h2>
        {% for task in priority_tasks %}
        <div class="task {{ priority.lower() }} {% if task.is_completed %}completed{% endif %}">
            <h3>{% if task.is_completed %}✅{% else %}⏳{% endif %} #{{ task.id }}: {{ task.description }}</h3>
            <p><strong>Category:</strong> {{ task.category }}</p>
            {% if task.due_date %}
            <p><strong>Due Date:</strong> {{ task.due_date }}</p>
            {% endif %}
            {% if task.tags %}
            <p><strong>Tags:</strong> {{ task.tags|join(', ') }}</p>
            {% endif %}
            {% if task.notes %}
            <p><strong>Notes:</strong> {{ task.notes }}</p>
            {% endif %}
        </div>
        {% endfor %}
    </div>
    {% endif %}
    {% endfor %}

    <div class="section">
        <h2>Tasks by Category</h2>
        {% for category, cat_tasks in tasks_by_category.items() %}
        <h3>{{ category }}</h3>
        {% for task in cat_tasks %}
        <div class="task {% if task.is_completed %}completed{% endif %}">
            <strong>{% if task.is_completed %}✅{% else %}⏳{% endif %} {{ task.description }}</strong>
            <span class="priority-badge priority-{{ task.priority.value.lower() }}">{{ task.priority.value }}</span>
        </div>
        {% endfor %}
        {% endfor %}
    </div>

</body>
</html>
            """

            # Prepare data
            completed_tasks = sum(1 for t in tasks if t.is_completed)
            pending_tasks = len(tasks) - completed_tasks
            completion_rate = int(completed_tasks / len(tasks) * 100) if tasks else 0

            # Group tasks
            tasks_by_priority = {
                'High': [t for t in tasks if t.priority.value == 'High'],
                'Medium': [t for t in tasks if t.priority.value == 'Medium'],
                'Low': [t for t in tasks if t.priority.value == 'Low']
            }

            tasks_by_category = {}
            for task in tasks:
                if task.category not in tasks_by_category:
                    tasks_by_category[task.category] = []
                tasks_by_category[task.category].append(task)

            # Render template
            template = Template(html_template)
            html_content = template.render(
                generated_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                total_tasks=len(tasks),
                completed_tasks=completed_tasks,
                pending_tasks=pending_tasks,
                completion_rate=completion_rate,
                tasks_by_priority=tasks_by_priority,
                tasks_by_category=tasks_by_category
            )

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)

            return True

        except Exception as e:
            print(f"Error exporting to HTML: {e}")
            return False

    @staticmethod
    def export_to_json(tasks: List, filepath: str = "data/exports/tasks_export.json") -> bool:
        """Export tasks to JSON format."""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            data = {
                'generated': datetime.now().isoformat(),
                'total_tasks': len(tasks),
                'tasks': [t.to_dict() for t in tasks]
            }

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)

            return True

        except Exception as e:
            print(f"Error exporting to JSON: {e}")
            return False

    @staticmethod
    def export_to_csv(tasks: List, filepath: str = "data/exports/tasks_export.csv") -> bool:
        """Export tasks to CSV format."""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            with open(filepath, 'w', encoding='utf-8') as f:
                # Header
                f.write("ID,Description,Priority,Category,Status,Due Date,Created,Tags,Notes\n")

                # Tasks
                for task in tasks:
                    # Escape quotes in text fields
                    desc = task.description.replace('"', '""')
                    notes = task.notes.replace('"', '""') if task.notes else ""
                    tags = ";".join(task.tags) if task.tags else ""

                    status = "Completed" if task.is_completed else "Pending"
                    due = task.due_date.strftime('%Y-%m-%d') if task.due_date else ""
                    created = task.created_at.strftime('%Y-%m-%d')

                    f.write(f'{task.id},"{desc}",{task.priority.value},{task.category},{status},{due},{created},"{tags}","{notes}"\n')

            return True

        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False

    @staticmethod
    def generate_weekly_report(tasks: List, filepath: str = "data/exports/weekly_report.md") -> bool:
        """Generate a weekly summary report."""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            from datetime import timedelta

            today = datetime.now()
            week_start = today - timedelta(days=today.weekday())

            # Filter tasks from this week
            week_tasks = [
                t for t in tasks
                if t.created_at >= week_start
            ]

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# Weekly Report\n\n")
                f.write(f"**Week of:** {week_start.strftime('%Y-%m-%d')}\n\n")

                f.write("## Summary\n\n")
                f.write(f"- Tasks Created: {len(week_tasks)}\n")
                f.write(f"- Tasks Completed: {sum(1 for t in week_tasks if t.is_completed)}\n")
                f.write(f"- High Priority: {sum(1 for t in week_tasks if t.priority.value == 'High')}\n\n")

                f.write("## This Week's Tasks\n\n")
                for task in week_tasks:
                    status = "✅" if task.is_completed else "⏳"
                    f.write(f"- {status} [{task.priority.value}] {task.description}\n")

                f.write("\n## Goals for Next Week\n\n")
                f.write("- [ ] Complete pending high priority tasks\n")
                f.write("- [ ] Review and update task priorities\n")
                f.write("- [ ] Clear backlog items\n")

            return True

        except Exception as e:
            print(f"Error generating weekly report: {e}")
            return False
