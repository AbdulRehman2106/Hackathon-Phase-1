"""Pomodoro timer and time tracking service."""
import time
from datetime import datetime, timedelta
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.text import Text

console = Console()

class TimeTracker:
    """Pomodoro timer implementation."""

    def __init__(self, work_mins: int = 25, break_mins: int = 5):
        self.work_seconds = work_mins * 60
        self.break_seconds = break_mins * 60

    def format_time(self, seconds: int) -> str:
        """Format seconds as MM:SS."""
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins:02d}:{secs:02d}"

    def start_pomodoro(self, task_description: str) -> int:
        """Start a Pomodoro session and return elapsed time."""
        console.print(f"\n[bold green]Starting Pomodoro for:[/bold green] {task_description}")
        console.print(f"[yellow]Work time: {self.work_seconds // 60} minutes[/yellow]\n")

        start_time = time.time()
        remaining = self.work_seconds

        try:
            with Live(console=console, refresh_per_second=1) as live:
                while remaining > 0:
                    timer_text = Text.assemble(
                        ("\n⏱️  ", "bold yellow"),
                        (self.format_time(remaining), "bold white"),
                        ("\n\n", ""),
                        ("Press Ctrl+C to stop early", "dim")
                    )
                    panel = Panel(
                        timer_text,
                        title="[bold green]Pomodoro Timer[/bold green]",
                        border_style="green"
                    )
                    live.update(panel)
                    time.sleep(1)
                    remaining -= 1

            elapsed = int(time.time() - start_time)
            console.print("\n[bold green]✓ Pomodoro completed! Great work![/bold green]")
            console.print(f"[yellow]Take a {self.break_seconds // 60} minute break.[/yellow]\n")
            return elapsed

        except KeyboardInterrupt:
            elapsed = int(time.time() - start_time)
            console.print(f"\n[yellow]Timer stopped. Time tracked: {elapsed // 60} mins[/yellow]\n")
            return elapsed

    def quick_timer(self, minutes: int, description: str) -> int:
        """Quick custom timer."""
        console.print(f"\n[bold cyan]Timer started:[/bold cyan] {description}")
        console.print(f"[yellow]Duration: {minutes} minutes[/yellow]\n")

        start_time = time.time()
        remaining = minutes * 60

        try:
            with Live(console=console, refresh_per_second=1) as live:
                while remaining > 0:
                    timer_text = Text(
                        f"\n⏱️  {self.format_time(remaining)}\n",
                        style="bold white",
                        justify="center"
                    )
                    panel = Panel(timer_text, title="Timer", border_style="cyan")
                    live.update(panel)
                    time.sleep(1)
                    remaining -= 1

            elapsed = int(time.time() - start_time)
            console.print("\n[bold green]✓ Timer completed![/bold green]\n")
            return elapsed

        except KeyboardInterrupt:
            elapsed = int(time.time() - start_time)
            console.print(f"\n[yellow]Stopped at {elapsed // 60} mins[/yellow]\n")
            return elapsed
