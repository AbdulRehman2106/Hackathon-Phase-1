"""Animation service for beautiful terminal animations."""
import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.spinner import Spinner
from rich.progress import Progress, SpinnerColumn, TextColumn
import pyfiglet

console = Console()


def get_terminal_width():
    """Get current terminal width dynamically."""
    width = console.size.width
    return width if width > 40 else 80  # Minimum 80, dynamic based on terminal


class AnimationService:
    """Handles all terminal animations and effects."""

    @staticmethod
    def animated_welcome():
        """Display animated welcome banner with ASCII art and full-width underlines."""
        console.clear()

        # Get dynamic terminal width
        term_width = get_terminal_width()
        underline = "━" * term_width

        # Welcome ASCII art with Big Money-ne font
        welcome_art = pyfiglet.figlet_format("Welcome!", font="big_money-ne")

        # Animated welcome message with full-width underline
        console.print()
        console.print(f"[bold cyan]{underline}[/bold cyan]")
        console.print()

        # Animate each line with center alignment based on terminal width
        lines = welcome_art.split("\n")
        for line in lines:
            if line.strip():
                console.print(f"[bold yellow]{line:^{term_width}}[/bold yellow]", justify="center")
                time.sleep(0.1)

        time.sleep(0.3)

        # Animated subtitle centered under ASCII art
        console.print()
        subtitle = Text()
        subtitle.append("to ", style="bold white")
        subtitle.append("TODO CLI", style="bold magenta")
        subtitle.append(" - Your Productivity Companion", style="bold green")
        console.print(subtitle)

        # Bottom full-width underline
        console.print()
        console.print(f"[bold cyan]{underline}[/bold cyan]")

        # Loading animation
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True
        ) as progress:
            task = progress.add_task("[cyan]Initializing...", total=None)
            time.sleep(0.8)
            progress.update(task, description="[green]Ready!")
            time.sleep(0.3)

        console.print()

    @staticmethod
    def animated_exit():
        """Display animated exit banner with full-width underlines."""
        console.print()

        # Get dynamic terminal width
        term_width = get_terminal_width()
        underline = "━" * term_width

        # Top full-width underline
        console.print(f"[bold cyan]{underline}[/bold cyan]")
        console.print()

        # Thank you messages centered
        messages = [
            ("[cyan]Thank You For Using TODO CLI![/cyan]", 0.6),
            ("[yellow]Stay Productive![/yellow]", 0.6),
            ("[green]See You Soon![/green]", 0.6),
        ]

        for msg, delay in messages:
            console.print(f"{msg:^{term_width}}", justify="center")
            time.sleep(delay)

        time.sleep(0.3)

        # Animated ASCII art Goodbye with Big Money-ne font
        console.print()
        goodbye = pyfiglet.figlet_format("Goodbye!", font="big_money-ne")
        for line in goodbye.split("\n"):
            if line.strip():
                console.print(f"[bold magenta]{line:^{term_width}}[/bold magenta]", justify="center")
                time.sleep(0.08)

        # Bottom full-width underline
        console.print()
        console.print(f"[bold cyan]{underline}[/bold cyan]")
        console.print()

    @staticmethod
    def spinner_context(description: str, success_msg: str = "Done!"):
        """Context manager for spinner animation."""
        class SpinnerContext:
            def __enter__(self):
                self.progress = Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console,
                    transient=True
                )
                self.progress.start()
                self.task = self.progress.add_task(f"[cyan]{description}", total=None)
                return self

            def __exit__(self, exc_type, exc_val, exc_tb):
                if exc_type is None:
                    self.progress.update(self.task, description=f"[green]{success_msg}")
                    time.sleep(0.3)
                else:
                    self.progress.update(self.task, description=f"[red]Failed!")
                    time.sleep(0.3)
                self.progress.stop()

        return SpinnerContext()

    @staticmethod
    def animated_text(text: str, style: str = "cyan", delay: float = 0.03):
        """Print text with typing animation."""
        text_obj = Text()
        for char in text:
            text_obj.append(char, style=style)
            console.print(text_obj, end="")
            time.sleep(delay)
        console.print()

    @staticmethod
    def progress_animation(items: list, description: str = "Processing"):
        """Show progress bar animation for batch operations."""
        with Progress(console=console) as progress:
            task = progress.add_task(f"[cyan]{description}...", total=len(items))

            for item in items:
                yield item
                progress.advance(task)
                time.sleep(0.1)

    @staticmethod
    def pulse_text(text: str, cycles: int = 3):
        """Pulse text with color changes."""
        colors = ["red", "yellow", "green", "cyan", "blue", "magenta"]

        for _ in range(cycles):
            for color in colors:
                console.print(f"\r[{color}]{text}[/{color}]", end="")
                time.sleep(0.1)
        console.print()

    @staticmethod
    def slide_in_panel(title: str, content: str, width: int = 60):
        """Slide in a panel from left."""
        for i in range(1, width + 1, 3):
            panel = Panel(content, title=title, width=i, border_style="cyan")
            console.print(panel, end="")
            console.print("\r", end="")
            time.sleep(0.02)

        # Final full panel
        panel = Panel(content, title=title, width=width, border_style="cyan")
        console.print(panel)
