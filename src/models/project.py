"""Project model for grouping tasks."""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional

@dataclass
class Project:
    """Project for organizing tasks."""
    id: str
    name: str
    description: str = ""
    created_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

    def to_dict(self):
        d = asdict(self)
        d['created_at'] = self.created_at.isoformat()
        return d

    @classmethod
    def from_dict(cls, data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return cls(**data)
