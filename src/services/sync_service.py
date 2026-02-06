"""Basic cloud sync service (file-based)."""
import shutil
import os
from datetime import datetime

class SyncService:
    """Simple file-based sync service."""

    def __init__(self, local_path: str, sync_path: str):
        self.local_path = local_path
        self.sync_path = sync_path

    def push(self) -> bool:
        """Upload local file to sync location."""
        try:
            if not os.path.exists(self.local_path):
                return False

            os.makedirs(os.path.dirname(self.sync_path), exist_ok=True)
            shutil.copy2(self.local_path, self.sync_path)
            return True
        except:
            return False

    def pull(self) -> bool:
        """Download from sync location to local."""
        try:
            if not os.path.exists(self.sync_path):
                return False

            os.makedirs(os.path.dirname(self.local_path), exist_ok=True)
            shutil.copy2(self.sync_path, self.local_path)
            return True
        except:
            return False

    def get_sync_status(self) -> dict:
        """Get sync status information."""
        local_exists = os.path.exists(self.local_path)
        sync_exists = os.path.exists(self.sync_path)

        status = {
            "local_exists": local_exists,
            "sync_exists": sync_exists,
            "local_modified": None,
            "sync_modified": None,
            "needs_sync": False
        }

        if local_exists:
            status["local_modified"] = datetime.fromtimestamp(os.path.getmtime(self.local_path))

        if sync_exists:
            status["sync_modified"] = datetime.fromtimestamp(os.path.getmtime(self.sync_path))

        if local_exists and sync_exists:
            status["needs_sync"] = status["local_modified"] > status["sync_modified"]

        return status
