import json
import os
from dataclasses import dataclass, asdict
from typing import Optional

@dataclass
class AppSettings:
    """Application-wide settings."""
    # Storage
    storage_path: str = "data/tasks.json"
    backup_path: str = "data/backups/"
    backup_count: int = 10
    auto_backup: bool = True

    # UI
    theme: str = "dark"  # dark, light, matrix, ocean
    show_banner: bool = True

    # Features
    notifications_enabled: bool = True
    analytics_enabled: bool = True
    pomodoro_work_mins: int = 25
    pomodoro_break_mins: int = 5

    # Multi-user
    current_user: Optional[str] = None
    multi_user_enabled: bool = False

    # Security
    password_protected: bool = False

    # Cloud & API
    cloud_sync_enabled: bool = False
    api_server_enabled: bool = False
    api_port: int = 5000

    def save(self):
        """Save settings to config file."""
        os.makedirs("config", exist_ok=True)
        with open("config/app_config.json", 'w') as f:
            json.dump(asdict(self), f, indent=4)

def load_settings() -> AppSettings:
    """Load settings from config file."""
    config_file = "config/app_config.json"
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                data = json.load(f)
                return AppSettings(**data)
        except:
            pass
    return AppSettings()

def save_settings(settings: AppSettings):
    """Save settings to config file."""
    os.makedirs("config", exist_ok=True)
    with open("config/app_config.json", 'w') as f:
        json.dump(asdict(settings), f, indent=4)
