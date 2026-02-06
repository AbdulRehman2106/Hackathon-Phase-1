"""User model for multi-user support."""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional

@dataclass
class User:
    """User profile."""
    username: str
    email: str
    created_at: datetime = None
    last_login: Optional[datetime] = None
    hashed_password: str = ""

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

    def to_dict(self):
        d = asdict(self)
        d['created_at'] = self.created_at.isoformat()
        if self.last_login:
            d['last_login'] = self.last_login.isoformat()
        return d

    @classmethod
    def from_dict(cls, data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        if data.get('last_login'):
            data['last_login'] = datetime.fromisoformat(data['last_login'])
        return cls(**data)
