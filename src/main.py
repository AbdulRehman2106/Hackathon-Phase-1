"""
TODO CLI - Simple & Clean Task Manager
Core Features: Add, Delete, Update, View, Complete Tasks
Multi-User Support with Login/Register
"""
import sys
import os
import io
import json
import threading
import socket

# Set UTF-8 encoding for Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(__file__))

import random
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
from PIL import Image
from models.task import Priority
from managers.todo_manager import TodoManager
from managers.user_manager import UserManager
from managers.project_manager import ProjectManager
from services.animation_service import AnimationService
from services.calendar_service import CalendarService
from services.export_service import ExportService
from utils.auth import AuthService
from config.settings import load_settings

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich.progress import Progress, BarColumn, TextColumn
from rich.table import Table
from rich.text import Text

console = Console(legacy_windows=False)


QUOTES = [
    "The only way to do great work is to love what you do.",
    "Action is the foundational key to all success.",
    "Stay focused and never give up!",
]

# Theme definitions for Theme Switcher
THEMES = {
    "dark": {
        "primary": "magenta",
        "secondary": "cyan",
        "accent": "yellow",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "background": "#1a1a2e",
        "name": "Dark Night"
    },
    "light": {
        "primary": "blue",
        "secondary": "green",
        "accent": "orange",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "background": "#ffffff",
        "name": "Light Day"
    },
    "ocean": {
        "primary": "cyan",
        "secondary": "blue",
        "accent": "magenta",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "background": "#0a1628",
        "name": "Ocean Blue"
    },
    "matrix": {
        "primary": "green",
        "secondary": "bright_green",
        "accent": "white",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "background": "#000000",
        "name": "Matrix"
    },
    "sunset": {
        "primary": "red",
        "secondary": "yellow",
        "accent": "magenta",
        "success": "green",
        "warning": "orange1",
        "danger": "red",
        "background": "#1a0a0a",
        "name": "Sunset"
    },
    "purple": {
        "primary": "magenta",
        "secondary": "purple",
        "accent": "cyan",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "background": "#1a0a1a",
        "name": "Purple Dream"
    },
    "fire": {
        "primary": "orange1",
        "secondary": "red",
        "accent": "yellow",
        "success": "green",
        "warning": "orange1",
        "danger": "red",
        "background": "#1a0a00",
        "name": "Fire Blaze"
    },
    "ice": {
        "primary": "cyan",
        "secondary": "bright_cyan",
        "accent": "white",
        "success": "green",
        "warning": "cyan",
        "danger": "blue",
        "background": "#001a1a",
        "name": "Ice Crystal"
    },
    "gold": {
        "primary": "yellow",
        "secondary": "gold1",
        "accent": "white",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "background": "#1a1a00",
        "name": "Golden Lux"
    },
    "forest": {
        "primary": "green",
        "secondary": "bright_green",
        "accent": "yellow",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "background": "#001a00",
        "name": "Forest"
    },
    "neon": {
        "primary": "magenta",
        "secondary": "cyan",
        "accent": "bright_magenta",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "background": "#0a001a",
        "name": "Neon Night"
    },
    "rose": {
        "primary": "red",
        "secondary": "pink",
        "accent": "magenta",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "background": "#1a0010",
        "name": "Rose Garden"
    }
}

# Animated emoji sequences for progress animations
COMPLETION_EMOJIS = ["🎉", "✨", "⭐", "🚀", "💪", "🔥", "🌟", "💯", "🎯", "🏆"]
XP_GAIN_EMOJIS = ["⚡", "💫", "✨", "🌟", "💪"]


class TodoApp:
    """Main Todo Application"""

    def __init__(self):
        self.settings = load_settings()
        self.current_theme = self.settings.theme if self.settings.theme in THEMES else "dark"
        self.animator = AnimationService()
        self.auth = AuthService()
        self.user_manager = UserManager()
        self.project_manager = ProjectManager()
        self.calendar = CalendarService()
        self.export = ExportService()
        self.xp_progress = 0
        self.level = 1
        self.xp_since_level = 0

        # Set storage path based on user
        storage_path = "data/tasks.json"
        if self.settings.current_user:
            storage_path = self.user_manager.get_user_tasks_path(self.settings.current_user)

        self.manager = TodoManager(storage_path)

    def show_welcome(self):
        """Show welcome screen with login/register options"""
        self.animator.animated_welcome()

        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']

        console.print(f"\n[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
        console.print(f"[bold {primary}]║[/bold {primary}]       [bold {accent}]👋 WELCOME TO TODO CLI 👋[/bold {accent}]      [bold {primary}]║[/bold {primary}]")
        console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

        console.print(f"  [bold {primary}]1.[/bold {primary}] [{success}]Login[/{success}]        - Already have an account")
        console.print(f"  [bold {primary}]2.[/bold {primary}] [{warning}]Register[/{warning}]    - Create new account")
        console.print(f"  [bold {primary}]3.[/bold {primary}] [{primary}]Guest Mode[/{primary}]    - Use without login")
        console.print(f"  [bold {primary}]0.[/bold {primary}] [{warning}]Exit[/{warning}]\n")

        choice = Prompt.ask("Select", choices=["0", "1", "2", "3"], default="1")

        if choice == "0":
            self.animator.animated_exit()
            sys.exit(0)
        elif choice == "1":
            self.do_login()
        elif choice == "2":
            self.do_register()
        elif choice == "3":
            self.settings.current_user = None
            console.print(f"\n[bold {warning}]Guest Mode - Tasks won't be saved[/bold {warning}]\n")

    def do_login(self):
        """Login with username and password"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']
        danger = tc['danger']

        users = self.user_manager.get_all_users()

        if not users:
            console.print(f"\n[bold {warning}]No accounts exist. Please register first.[/bold {warning}]\n")
            self.do_register()
            return

        console.print(f"\n[bold {primary}]Available users:[/bold {primary}] " + ", ".join([u.username for u in users]) + "\n")

        for attempt in range(3):
            username = Prompt.ask(f"\n[bold {accent}]Username[/bold {accent}]")
            password = Prompt.ask(f"[bold {accent}]Password[/bold {accent}]", password=True)

            if self.user_manager.verify_user(username, password):
                self.settings.current_user = username
                self.settings.save()
                console.print(f"\n[bold {success}]✓ Welcome back, {username}![/bold {success}]\n")
                return
            else:
                console.print(f"\n[bold {danger}]Invalid credentials! {2-attempt} attempts left[/bold {danger}]\n")

        console.print(f"\n[bold {danger}]Too many failed attempts.[/bold {danger}]\n")
        sys.exit(1)

    def do_register(self):
        """Create new user account"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']
        danger = tc['danger']

        console.print(f"\n[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
        console.print(f"[bold {primary}]║[/bold {primary}]       [bold {accent}]📝 CREATE NEW ACCOUNT 📝[/bold {accent}]      [bold {primary}]║[/bold {primary}]")
        console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

        username = Prompt.ask(f"\n[bold {accent}]Username[/bold {accent}]")
        password = Prompt.ask(f"[bold {accent}]Password[/bold {accent}]", password=True)
        confirm = Prompt.ask(f"[bold {accent}]Confirm Password[/bold {accent}]", password=True)

        if password != confirm:
            console.print(f"\n[bold {danger}]Passwords don't match![/bold {danger}]\n")
            return

        email = Prompt.ask(f"[bold {accent}]Email (optional)[/bold {accent}]", default="")

        if self.user_manager.create_user(username, password, email):
            self.settings.current_user = username
            self.settings.save()
            console.print(f"\n[bold {success}]✓ Account created! Welcome, {username}![/bold {success}]\n")
        else:
            console.print(f"\n[bold {danger}]Username already exists![/bold {danger}]\n")

    def show_dashboard(self):
        """Show dashboard with task stats and theme colors"""
        stats = self.manager.get_stats()
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']

        console.print(f"\n[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
        console.print(f"[bold {primary}]║[/bold {primary}]       [bold {accent}]📊 DASHBOARD 📊[/bold {accent}]              [bold {primary}]║[/bold {primary}]")
        console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

        console.print(f"  [bold]Total Tasks:[/bold] [cyan]{stats['total']}[/cyan]")
        console.print(f"  [green]Completed:[/green] [green]{stats['completed']}[/green]")
        console.print(f"  [yellow]Pending:[/yellow] [yellow]{stats['pending']}[/yellow]")
        console.print(f"  [bold]Progress:[/bold] [{primary}]{stats['percent']:.1f}%[/{primary}]\n")

        # Progress bar with theme color
        with Progress(BarColumn(bar_width=25, complete_style=tc['success']), TextColumn("{task.percentage:.0f}%"), console=console, transient=True) as prog:
            prog.add_task("", total=100, completed=stats['percent'])

        console.print(f"\n[dim]{random.choice(QUOTES)}[/dim]\n")

    def show_tasks(self):
        """Show all tasks in a table with theme colors"""
        tasks = self.manager.get_all_tasks()
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']
        secondary = tc['secondary']

        console.print(f"\n[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
        console.print(f"[bold {primary}]║[/bold {primary}]        [bold {accent}]📋 ALL TASKS 📋[/bold {accent}]            [bold {primary}]║[/bold {primary}]")
        console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

        if not tasks:
            console.print("[yellow]No tasks found. Add some tasks![/yellow]\n")
            return

        table = Table(show_header=True, header_style=f"bold {secondary}")
        table.add_column("ID", width=5, style=secondary)
        table.add_column("Task", width=40)
        table.add_column("Priority", width=10)
        table.add_column("Status", width=12)
        table.add_column("Due Date", width=12)

        for t in tasks:
            status = "✅ Done" if t.is_completed else "⏳ Pending"
            priority_style = "red" if t.priority.value == "High" else "yellow" if t.priority.value == "Medium" else "green"
            due = t.due_date.strftime("%Y-%m-%d") if t.due_date else "-"

            table.add_row(
                f"#{t.id}",
                t.description[:40],
                f"[{priority_style}]{t.priority.value}[/{priority_style}]",
                status,
                due
            )

        console.print(table)

    def add_task(self):
        """Add a new task with theme colors"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']

        console.print(f"\n[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
        console.print(f"[bold {primary}]║[/bold {primary}]         [bold {accent}]➕ ADD NEW TASK ➕[/bold {accent}]         [bold {primary}]║[/bold {primary}]")
        console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

        desc = Prompt.ask("Task description")
        if not desc.strip():
            console.print(f"\n[bold {warning}]Description cannot be empty![/bold {warning}]\n")
            return

        console.print("Priority: [1] Low  [2] Medium  [3] High")
        p = Prompt.ask("Select", choices=["1", "2", "3"], default="2")
        priority = {"1": Priority.LOW, "2": Priority.MEDIUM, "3": Priority.HIGH}[p]

        task = self.manager.add_task(desc, priority)
        console.print(f"\n[bold {success}]✓ Task added: #{task.id} - {task.description}[/bold {success}]\n")

        # XP gain animation
        console.print(f"[bold {accent}]✨ +10 XP[/bold {accent}] ", end="", flush=True)
        for emoji in random.sample(XP_GAIN_EMOJIS, 3):
            console.print(f"[bold {accent}]{emoji}[/bold {accent}] ", end="", flush=True)
            import time
            time.sleep(0.05)
        console.print("\n")

    def update_task(self):
        """Update an existing task with theme colors"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        secondary = tc['secondary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']
        danger = tc['danger']

        self.show_tasks()
        tasks = self.manager.get_all_tasks()

        if not tasks:
            return

        console.print(f"\n[bold {secondary}]Enter task ID to update (0 to cancel)[/bold {secondary}]\n")
        tid = IntPrompt.ask("Task ID", default=0)

        if tid == 0:
            return

        task = self.manager.get_task_by_id(tid)
        if not task:
            console.print(f"\n[bold {danger}]Task #{tid} not found![/bold {danger}]\n")
            return

        console.print(f"\n[bold]Current: {task.description}[/bold]\n")
        new_desc = Prompt.ask("New description (leave empty to keep)", default="")

        if new_desc.strip():
            task.description = new_desc.strip()
            self.manager._save()
            console.print(f"\n[bold {success}]✓ Task updated![/bold {success}]\n")

    def delete_task(self):
        """Delete a task with theme colors"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        secondary = tc['secondary']
        accent = tc['accent']
        success = tc['success']
        danger = tc['danger']

        self.show_tasks()
        tasks = self.manager.get_all_tasks()

        if not tasks:
            return

        console.print(f"\n[bold {danger}]Enter task ID to delete (0 to cancel)[/bold {danger}]\n")
        tid = IntPrompt.ask("Task ID", default=0)

        if tid == 0:
            return

        task = self.manager.get_task_by_id(tid)
        if not task:
            console.print(f"\n[bold {danger}]Task #{tid} not found![/bold {danger}]\n")
            return

        if self.manager.delete_task(tid):
            console.print(f"\n[bold {success}]✓ Task #{tid} deleted![/bold {success}]\n")
        else:
            console.print(f"\n[bold {danger}]Failed to delete task![/bold {danger}]\n")

    def mark_complete(self):
        """Mark a task as complete/incomplete with theme colors"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        secondary = tc['secondary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']

        self.show_tasks()
        tasks = [t for t in self.manager.get_all_tasks() if not t.is_completed]

        if not tasks:
            console.print(f"\n[bold {warning}]No pending tasks to complete.[/bold {warning}]\n")
            return

        console.print(f"\n[bold {success}]Enter task ID to complete (0 to cancel)[/bold {success}]\n")
        tid = IntPrompt.ask("Task ID", default=0)

        if tid == 0:
            return

        if self.manager.toggle_task(tid):
            self.animate_task_complete(tid)
        else:
            console.print(f"\n[bold {warning}]Failed to complete task![/bold {warning}]\n")

    def show_calendar(self):
        """Show calendar view with options"""
        tasks = self.manager.get_all_tasks()
        self.calendar.show_calendar_menu(tasks)

    def export_tasks(self):
        """Export tasks with theme colors"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']

        console.print(f"\n[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
        console.print(f"[bold {primary}]║[/bold {primary}]        [bold {accent}]📤 EXPORT TASKS 📤[/bold {accent}]          [bold {primary}]║[/bold {primary}]")
        console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

        console.print(f"  [bold {primary}]1.[/bold {primary}] Export to Markdown")
        console.print(f"  [bold {primary}]2.[/bold {primary}] Export to HTML (Shareable)")
        console.print(f"  [bold {primary}]3.[/bold {primary}] Export to Web Page")
        console.print(f"  [bold {primary}]4.[/bold {primary}] Export to JSON")
        console.print(f"  [bold {primary}]5.[/bold {primary}] Export to CSV")
        console.print(f"  [bold {primary}]6.[/bold {primary}] Generate Shareable Link")
        console.print(f"  [bold {primary}]0.[/bold {primary}] Back\n")

        choice = Prompt.ask("Select", choices=["0", "1", "2", "3", "4", "5", "6"], default="0")

        tasks = self.manager.get_all_tasks()

        if choice == "1":
            content = self.export.export_to_markdown(tasks)
            with open("data/tasks_export.md", "w", encoding="utf-8") as f:
                f.write(content)
            console.print(f"\n[bold {success}]✓ Saved to: data/tasks_export.md ({len(content)} chars)[/bold {success}]\n")
        elif choice == "2":
            content = self.export.export_to_html(tasks)
            with open("data/tasks_export.html", "w", encoding="utf-8") as f:
                f.write(content)
            console.print(f"\n[bold {success}]✓ Saved to: data/tasks_export.html ({len(content)} bytes)[/bold {success}]\n")
        elif choice == "3":
            content = self._generate_web_export(tasks)
            with open("data/tasks_web.html", "w", encoding="utf-8") as f:
                f.write(content)
            console.print(f"\n[bold {success}]✓ Web page saved to: data/tasks_web.html[/bold {success}]\n")
            console.print("[bold]Open in browser to share with others![/bold]\n")
        elif choice == "4":
            content = self.export.export_to_json(tasks)
            with open("data/tasks_export.json", "w", encoding="utf-8") as f:
                f.write(content)
            console.print(f"\n[bold {success}]✓ Saved to: data/tasks_export.json ({len(content)} bytes)[/bold {success}]\n")
        elif choice == "5":
            content = self.export.export_to_csv(tasks)
            with open("data/tasks_export.csv", "w", encoding="utf-8") as f:
                f.write(content)
            console.print(f"\n[bold {success}]✓ Saved to: data/tasks_export.csv ({len(content)} bytes)[/bold {success}]\n")
        elif choice == "6":
            console.print(f"\n[bold {warning}]📋 Shareable Link Info:[/bold {warning}]\n")
            console.print("  1. Export as HTML (option 2 or 3)")
            console.print("  2. Share the file or host it online")
            console.print("  3. Use services like GitHub Pages, Netlify\n")
            console.print("[bold]Generated shareable content:[/bold]\n")
            stats = self.manager.get_stats()
            console.print(f"  • {stats['total']} total tasks")
            console.print(f"  • {stats['completed']} completed")
            console.print(f"  • {stats['percent']:.1f}% progress\n")

    def _generate_web_export(self, tasks):
        """Generate a beautiful shareable web page"""
        stats = self.manager.get_stats()
        completed_tasks = [t for t in tasks if t.is_completed]
        pending_tasks = [t for t in tasks if not t.is_completed]

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Tasks - TODO CLI Export</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 40px 20px; }}
        .container {{ max-width: 600px; margin: 0 auto; }}
        .header {{ text-align: center; color: white; margin-bottom: 30px; }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .stats {{ display: flex; justify-content: center; gap: 20px; margin-bottom: 30px; }}
        .stat {{ background: rgba(255,255,255,0.2); padding: 15px 25px; border-radius: 10px; text-align: center; color: white; }}
        .stat-value {{ font-size: 1.5em; font-weight: bold; }}
        .progress-bar {{ width: 100%; height: 20px; background: rgba(255,255,255,0.3); border-radius: 10px; overflow: hidden; margin-bottom: 30px; }}
        .progress-fill {{ height: 100%; background: linear-gradient(90deg, #00c853, #69f0ae); border-radius: 10px; transition: width 0.5s; }}
        .card {{ background: white; border-radius: 20px; padding: 25px; margin-bottom: 20px; box-shadow: 0 10px 40px rgba(0,0,0,0.2); }}
        .card h2 {{ color: #333; margin-bottom: 15px; font-size: 1.3em; }}
        .task {{ padding: 12px 0; border-bottom: 1px solid #eee; display: flex; align-items: center; gap: 10px; }}
        .task:last-child {{ border-bottom: none; }}
        .check {{ width: 24px; height: 24px; border-radius: 50%; border: 3px solid #667eea; }}
        .check.done {{ background: #00c853; border-color: #00c853; }}
        .task.done .text {{ text-decoration: line-through; opacity: 0.5; }}
        .text {{ flex: 1; color: #333; }}
        .priority {{ padding: 4px 10px; border-radius: 15px; font-size: 0.8em; }}
        .priority.high {{ background: #ff5252; color: white; }}
        .priority.medium {{ background: #ffc107; color: #333; }}
        .priority.low {{ background: #4caf50; color: white; }}
        .footer {{ text-align: center; color: white; opacity: 0.8; margin-top: 20px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 My Tasks</h1>
            <p>Exported from TODO CLI</p>
        </div>
        <div class="stats">
            <div class="stat"><div class="stat-value">{stats['total']}</div><div>Total</div></div>
            <div class="stat"><div class="stat-value">{stats['completed']}</div><div>Done</div></div>
            <div class="stat"><div class="stat-value">{stats['pending']}</div><div>Pending</div></div>
        </div>
        <div class="progress-bar"><div class="progress-fill" style="width: {stats['percent']}%"></div></div>
        <div class="card">
            <h2>⏳ Pending Tasks ({len(pending_tasks)})</h2>
"""
        for t in pending_tasks:
            p = t.priority.value.lower() if hasattr(t.priority, 'value') else 'medium'
            html += f'''            <div class="task">
                <div class="check"></div>
                <div class="text">{t.description}</div>
                <div class="priority {p}">{t.priority.value if hasattr(t.priority, 'value') else t.priority}</div>
            </div>
'''
        html += '''        </div>
        <div class="card">
            <h2>✅ Completed Tasks (''' + str(len(completed_tasks)) + ''')</h2>
'''
        for t in completed_tasks:
            p = t.priority.value.lower() if hasattr(t.priority, 'value') else 'medium'
            html += f'''            <div class="task done">
                <div class="check done"></div>
                <div class="text">{t.description}</div>
                <div class="priority {p}">{t.priority.value if hasattr(t.priority, 'value') else t.priority}</div>
            </div>
'''
        html += '''        </div>
        <div class="footer">
            <p>Generated with TODO CLI</p>
        </div>
    </div>
</body>
</html>'''
        return html

    def show_main_menu(self):
        """Show main menu with theme colors"""
        while True:
            self.show_dashboard()

            # Get theme colors
            tc = THEMES[self.current_theme]
            primary = tc['primary']
            secondary = tc['secondary']
            accent = tc['accent']
            success = tc['success']
            warning = tc['warning']
            danger = tc['danger']

            console.print(f"[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
            console.print(f"[bold {primary}]║[/bold {primary}]         [bold {accent}]📋 TODO MENU 📋[/bold {accent}]           [bold {primary}]║[/bold {primary}]")
            console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

            console.print(f"  [bold {secondary}]1.[/bold {secondary}] [{success}]Add Task[/{success}]         - Add new task")
            console.print(f"  [bold {secondary}]2.[/bold {secondary}] [{secondary}]View Tasks[/{secondary}]       - View all tasks")
            console.print(f"  [bold {secondary}]3.[/bold {secondary}] [{warning}]Update Task[/{warning}]   - Edit task")
            console.print(f"  [bold {secondary}]4.[/bold {secondary}] [{danger}]Delete Task[/{danger}]       - Remove task")
            console.print(f"  [bold {secondary}]5.[/bold {secondary}] [{success}]Complete Task[/{success}]  - Mark done")
            console.print(f"  [bold {secondary}]6.[/bold {secondary}] [{primary}]Calendar[/{primary}]     - View calendar")
            console.print(f"  [bold {secondary}]7.[/bold {secondary}] [{secondary}]Export[/{secondary}]           - Export tasks")
            console.print(f"  [bold {secondary}]8.[/bold {secondary}] [{warning}]Progress[/{warning}]       - Level & XP progress")
            console.print(f"  [bold {secondary}]T.[/bold {secondary}] [{primary}]Theme[/{primary}]         - Switch color theme")
            if self.settings.current_user:
                console.print(f"  [bold {secondary}]U.[/bold {secondary}] [{warning}]Switch User[/{warning}]   - ({self.settings.current_user})")
            else:
                console.print(f"  [bold {secondary}]U.[/bold {secondary}] [{warning}]Login[/{warning}]          - Login or register")
            console.print(f"  [bold {secondary}]Q.[/bold {secondary}] [{danger}]Quit[/{danger}]             - Exit app ({THEMES[self.current_theme]['name']})\n")

            choice = Prompt.ask("Select",
                              choices=["1", "2", "3", "4", "5", "6", "7", "8", "t", "u", "q"],
                              default="2").lower()

            if choice == "1":
                self.add_task()
            elif choice == "2":
                self.show_tasks()
                input("\n[bold]Press Enter to continue...[/bold]")
            elif choice == "3":
                self.update_task()
            elif choice == "4":
                self.delete_task()
            elif choice == "5":
                self.mark_complete()
            elif choice == "6":
                self.show_calendar()
            elif choice == "7":
                self.export_tasks()
            elif choice == "8":
                self.show_level_progress()
                input("\n[bold]Press Enter to continue...[/bold]")
            elif choice == "t":
                self.switch_theme()
            elif choice == "u":
                self.handle_user_switch()
            elif choice == "q":
                self.animator.animated_exit()
                break

    def handle_user_switch(self):
        """Handle user switch/login with theme colors"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']
        secondary = tc['secondary']

        console.print(f"\n[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
        console.print(f"[bold {primary}]║[/bold {primary}]        [bold {accent}]👤 USER MENU 👤[/bold {accent}]            [bold {primary}]║[/bold {primary}]")
        console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

        if self.settings.current_user:
            console.print(f"[bold]Logged in as:[/bold] {self.settings.current_user}\n")
            console.print(f"  [bold {primary}]1.[/bold {primary}] Switch User")
            console.print(f"  [bold {primary}]2.[/bold {primary}] Logout")
            console.print(f"  [bold {primary}]0.[/bold {primary}] Back\n")

            choice = Prompt.ask("Select", choices=["0", "1", "2"], default="0")

            if choice == "1":
                self.settings.current_user = None
                self.do_login()
            elif choice == "2":
                self.settings.current_user = None
                console.print(f"\n[bold {warning}]Logged out.[/bold {warning}]\n")
        else:
            console.print(f"  [bold {primary}]1.[/bold {primary}] Login")
            console.print(f"  [bold {primary}]2.[/bold {primary}] Register")
            console.print(f"  [bold {primary}]0.[/bold {primary}] Back\n")

            choice = Prompt.ask("Select", choices=["0", "1", "2"], default="1")

            if choice == "1":
                self.do_login()
            elif choice == "2":
                self.do_register()

    def switch_theme(self):
        """Switch between themes"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']

        console.print(f"\n[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
        console.print(f"[bold {primary}]║[/bold {primary}]        [bold {accent}]🎨 THEME SWITCHER 🎨[/bold {accent}]        [bold {primary}]║[/bold {primary}]")
        console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

        theme_list = list(THEMES.keys())
        for i, (key, theme) in enumerate(THEMES.items(), 1):
            marker = "→" if key == self.current_theme else " "
            theme_icon = {
                "dark": "🌙", "light": "☀️", "ocean": "🌊",
                "matrix": "🔢", "sunset": "🌅", "purple": "💜",
                "fire": "🔥", "ice": "❄️", "gold": "👑",
                "forest": "🌲", "neon": "💡", "rose": "🌹"
            }.get(key, "🎨")
            console.print(f"  [{marker}] {i}. {theme_icon} {theme['name']}")

        console.print(f"\n[bold]Current theme:[/bold] {THEMES[self.current_theme]['name']}")
        console.print("  [bold]Enter theme number to switch, 0 to cancel[/bold]\n")

        choice = Prompt.ask("Select", choices=["0"] + [str(i) for i in range(1, len(theme_list)+1)], default="0")

        if choice != "0":
            new_theme = theme_list[int(choice) - 1]
            old_theme = self.current_theme
            self.current_theme = new_theme
            self.settings.theme = new_theme
            self.settings.save()

            # Show theme switch animation with new colors
            new_colors = THEMES[new_theme]
            console.print(f"\n[bold {new_colors['primary']}]✓ Switched from {THEMES[old_theme]['name']} to {THEMES[new_theme]['name']}![/bold {new_colors['primary']}]\n")

            for _ in range(3):
                import time
                console.print(f"[bold {new_colors['accent']}]✨ {random.choice(XP_GAIN_EMOJIS)} ✨[/bold {new_colors['accent']}]")
                time.sleep(0.15)

            # Apply theme colors to UI elements
            self._apply_theme_colors()

    def _apply_theme_colors(self):
        """Apply current theme colors to UI elements"""
        colors = THEMES[self.current_theme]
        self.theme_colors = colors

        # Show color preview
        console.print(f"\n[bold]Theme Colors Applied:[/bold]\n")
        console.print(f"  Primary:   [{colors['primary']}]██████[/{colors['primary']}] {colors['primary']}")
        console.print(f"  Secondary: [{colors['secondary']}]██████[/{colors['secondary']}] {colors['secondary']}")
        console.print(f"  Accent:    [{colors['accent']}]██████[/{colors['accent']}] {colors['accent']}")
        console.print(f"  Success:   [{colors['success']}]██████[/{colors['success']}] {colors['success']}")
        console.print(f"  Warning:   [{colors['warning']}]██████[/{colors['warning']}] {colors['warning']}")
        console.print(f"  Danger:    [{colors['danger']}]██████[/{colors['danger']}] {colors['danger']}\n")

    def get_theme_color(self, color_type="primary"):
        """Get a color from current theme"""
        if hasattr(self, 'theme_colors') and self.theme_colors:
            return self.theme_colors.get(color_type, "white")
        return THEMES.get(self.current_theme, THEMES["dark"]).get(color_type, "white")

    def show_level_progress(self):
        """Show XP level progress with animations and theme colors"""
        tc = THEMES[self.current_theme]
        primary = tc['primary']
        accent = tc['accent']
        success = tc['success']
        warning = tc['warning']

        console.print(f"\n[bold {primary}]╔══════════════════════════════════════════╗[/bold {primary}]")
        console.print(f"[bold {primary}]║[/bold {primary}]      [bold {accent}]📈 LEVEL & PROGRESS 📈[/bold {accent}]      [bold {primary}]║[/bold {primary}]")
        console.print(f"[bold {primary}]╚══════════════════════════════════════════╝[/bold {primary}]\n")

        # Calculate level from XP
        tasks_completed = len([t for t in self.manager.get_all_tasks() if t.is_completed])
        self.level = 1 + (tasks_completed // 5)
        self.xp_since_level = tasks_completed % 5
        xp_for_next = 5

        console.print(f"  [bold]Level:[/bold] [cyan]{self.level}[/cyan]")
        console.print(f"  [bold]Tasks Completed:[/bold] [green]{tasks_completed}[/green]")
        console.print(f"  [bold]XP Progress:[/bold] [magenta]{self.xp_since_level}/{xp_for_next}[/magenta] to next level\n")

        # Animated progress bar
        console.print("[bold]Progress:[/bold] ", end="")
        bar_width = 20
        filled = int((self.xp_since_level / xp_for_next) * bar_width)
        for i in range(bar_width):
            if i < filled:
                console.print(f"[green]█[/green]", end="")
            elif i == filled:
                console.print(f"[yellow]▓[/yellow]", end="")
            else:
                console.print(f"[dim]░[/dim]", end="")
        console.print("\n")

        # Level titles
        titles = ["Novice", "Apprentice", "Skilled", "Expert", "Master", "Grand Master", "Legend", "Champion", "Elite", "Hero", "Legendary"]
        title_idx = min(self.level - 1, len(titles) - 1)
        console.print(f"  [bold]Title:[/bold] [yellow]{titles[title_idx]}[/yellow]\n")

        # Show badges earned
        console.print("[bold]Badges:[/bold] ")
        badges = ["🎯", "⭐", "🏆", "🔥", "💪", "🚀", "💎", "👑"]
        for i, badge in enumerate(badges):
            if i < self.level:
                console.print(f"[bold]{badge}[/bold]", end=" ")
            else:
                console.print(f"[dim]{badge}[/dim]", end=" ")
        console.print("\n")

        # Animated completion encouragement
        if self.xp_since_level >= 4:
            console.print(f"\n[bold green]🎉 Almost at level {self.level + 1}! Complete one more task![/bold green]\n")
        elif self.xp_since_level == 0 and self.level > 1:
            console.print(f"\n[bold yellow]⭐ Just reached Level {self.level}! Keep going![/bold yellow]\n")

    def animate_task_complete(self, task_id):
        """Show animated celebration when task is completed"""
        console.print("\n")
        for emoji in random.sample(COMPLETION_EMOJIS, min(5, len(COMPLETION_EMOJIS))):
            console.print(f"[bold green]{emoji}[/bold green] ", end="", flush=True)
            import time
            time.sleep(0.1)
        console.print("\n")
        console.print(f"[bold green]✓ Task #{task_id} completed! +25 XP[/bold green]\n")

    def run(self):
        """Run the application"""
        try:
            self.show_welcome()
            self.show_main_menu()
        except KeyboardInterrupt:
            console.print("\n\n[bold yellow]Goodbye! Stay productive![/bold yellow]\n")
        except Exception as e:
            console.print(f"\n[bold red]Error: {e}[/bold red]\n")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    try:
        app = TodoApp()
        app.run()
    except KeyboardInterrupt:
        console.print("\n\n[bold yellow]Goodbye![/bold yellow]\n")
