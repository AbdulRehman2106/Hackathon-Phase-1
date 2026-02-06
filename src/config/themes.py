"""Theme system for colorful UI customization."""

THEMES = {
    "dark": {
        "primary": "bright_cyan",
        "secondary": "bright_blue",
        "success": "bright_green",
        "warning": "bright_yellow",
        "error": "bright_red",
        "info": "bright_magenta",
        "dim": "dim white"
    },
    "light": {
        "primary": "blue",
        "secondary": "cyan",
        "success": "green",
        "warning": "yellow",
        "error": "red",
        "info": "magenta",
        "dim": "dim black"
    },
    "matrix": {
        "primary": "bright_green",
        "secondary": "green",
        "success": "bright_white",
        "warning": "bright_green",
        "error": "bright_red",
        "info": "green",
        "dim": "dim green"
    },
    "ocean": {
        "primary": "bright_cyan",
        "secondary": "cyan",
        "success": "bright_blue",
        "warning": "bright_yellow",
        "error": "bright_red",
        "info": "blue",
        "dim": "dim cyan"
    }
}

def get_theme(name: str = "dark"):
    """Get theme colors by name."""
    return THEMES.get(name, THEMES["dark"])
