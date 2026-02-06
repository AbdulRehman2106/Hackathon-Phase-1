"""User management system."""
import json
import os
import bcrypt
from typing import List, Optional
from datetime import datetime
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models.user import User

class UserManager:
    """Manage user profiles."""

    def __init__(self, users_file: str = "data/users.json"):
        self.users_file = users_file
        self.users: List[User] = []
        self._load()

    def _save(self):
        """Save users to JSON."""
        os.makedirs(os.path.dirname(self.users_file), exist_ok=True)
        with open(self.users_file, 'w') as f:
            json.dump([u.to_dict() for u in self.users], f, indent=4)

    def _load(self):
        """Load users from JSON."""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r') as f:
                    data = json.load(f)
                    self.users = [User.from_dict(u) for u in data]
            except:
                self.users = []

    def get_all_users(self) -> List[User]:
        """Get all users."""
        return self.users

    def create_user(self, username: str, password: str, email: str = "") -> User:
        """Create a new user with password."""
        if self.get_user(username):
            return None

        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        user = User(username=username, email=email or f"{username}@example.com")
        user.hashed_password = hashed
        self.users.append(user)
        self._save()
        return user

    def verify_user(self, username: str, password: str) -> bool:
        """Verify user credentials."""
        user = self.get_user(username)
        if not user or not hasattr(user, 'hashed_password'):
            return False
        return bcrypt.checkpw(password.encode('utf-8'), user.hashed_password.encode('utf-8'))

    def get_user(self, username: str) -> Optional[User]:
        """Get user by username."""
        return next((u for u in self.users if u.username == username), None)

    def list_users(self) -> List[User]:
        """List all users."""
        return self.users

    def update_last_login(self, username: str):
        """Update user's last login time."""
        user = self.get_user(username)
        if user:
            user.last_login = datetime.now()
            self._save()

    def delete_user(self, username: str) -> bool:
        """Delete a user."""
        user = self.get_user(username)
        if user:
            self.users.remove(user)
            self._save()
            return True
        return False

    def get_user_tasks_path(self, username: str) -> str:
        """Get storage path for user's tasks."""
        return f"data/users/{username}_tasks.json"
