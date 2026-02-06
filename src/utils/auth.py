"""Authentication and password protection."""
import bcrypt
import os

class AuthService:
    """Handle password protection."""

    def __init__(self, auth_file: str = "config/.auth"):
        self.auth_file = auth_file

    def set_password(self, password: str):
        """Set or update the master password."""
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
        os.makedirs(os.path.dirname(self.auth_file), exist_ok=True)
        with open(self.auth_file, 'wb') as f:
            f.write(hashed)

    def verify_password(self, password: str) -> bool:
        """Verify password against stored hash."""
        if not os.path.exists(self.auth_file):
            return True  # No password set

        with open(self.auth_file, 'rb') as f:
            hashed = f.read()

        return bcrypt.checkpw(password.encode(), hashed)

    def is_protected(self) -> bool:
        """Check if password protection is enabled."""
        return os.path.exists(self.auth_file)

    def remove_password(self):
        """Disable password protection."""
        if os.path.exists(self.auth_file):
            os.remove(self.auth_file)
