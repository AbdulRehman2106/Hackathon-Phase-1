"""Backup and restore system for data protection."""
import json
import os
import shutil
from datetime import datetime
from typing import List, Optional

class BackupManager:
    """Manage task backups and restoration."""

    def __init__(self, backup_dir: str = "data/backups", max_backups: int = 10):
        self.backup_dir = backup_dir
        self.max_backups = max_backups
        os.makedirs(backup_dir, exist_ok=True)

    def create_backup(self, source_file: str, label: str = "auto") -> str:
        """Create a timestamped backup."""
        if not os.path.exists(source_file):
            raise FileNotFoundError(f"Source file not found: {source_file}")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"backup_{label}_{timestamp}.json"
        backup_path = os.path.join(self.backup_dir, backup_name)

        shutil.copy2(source_file, backup_path)
        self._cleanup_old_backups()

        return backup_path

    def list_backups(self) -> List[dict]:
        """List all available backups."""
        backups = []

        if not os.path.exists(self.backup_dir):
            return backups

        for filename in os.listdir(self.backup_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.backup_dir, filename)
                stat = os.stat(filepath)
                backups.append({
                    "filename": filename,
                    "path": filepath,
                    "size": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime)
                })

        # Sort by date (newest first)
        backups.sort(key=lambda x: x["modified"], reverse=True)
        return backups

    def restore_backup(self, backup_file: str, target_file: str) -> bool:
        """Restore from a backup file."""
        if not os.path.exists(backup_file):
            return False

        # Create a safety backup before restoring
        if os.path.exists(target_file):
            self.create_backup(target_file, "pre_restore")

        shutil.copy2(backup_file, target_file)
        return True

    def delete_backup(self, backup_file: str) -> bool:
        """Delete a specific backup."""
        try:
            if os.path.exists(backup_file):
                os.remove(backup_file)
                return True
        except Exception:
            pass
        return False

    def _cleanup_old_backups(self):
        """Keep only the most recent N backups."""
        backups = self.list_backups()

        if len(backups) > self.max_backups:
            # Delete oldest backups
            for backup in backups[self.max_backups:]:
                self.delete_backup(backup["path"])

    def get_backup_stats(self) -> dict:
        """Get backup statistics."""
        backups = self.list_backups()
        total_size = sum(b["size"] for b in backups)

        return {
            "count": len(backups),
            "total_size_mb": total_size / (1024 * 1024),
            "oldest": backups[-1]["modified"] if backups else None,
            "newest": backups[0]["modified"] if backups else None
        }
