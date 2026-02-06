from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

class Priority(Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

@dataclass
class Task:
    """Enhanced task model with enterprise features."""
    # Core fields
    id: int
    description: str
    priority: Priority = Priority.MEDIUM
    is_completed: bool = False
    category: str = "General"
    due_date: Optional[datetime] = None
    subtasks: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    # PHASE 1 fields: Analytics, Recurring, Time Tracking
    tags: List[str] = field(default_factory=list)
    recurring_pattern: Optional[str] = None  # "daily", "weekly", "monthly"
    last_recurrence: Optional[datetime] = None
    time_spent: int = 0  # seconds

    # PHASE 2 fields: Notes, Dependencies
    notes: str = ""
    dependencies: List[int] = field(default_factory=list)
    attachments: List[str] = field(default_factory=list)

    # PHASE 3 fields: Multi-user, Projects
    owner_id: Optional[str] = None
    project_id: Optional[str] = None
    updated_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d['priority'] = self.priority.value
        d['created_at'] = self.created_at.isoformat()
        if self.due_date:
            d['due_date'] = self.due_date.isoformat()
        if self.last_recurrence:
            d['last_recurrence'] = self.last_recurrence.isoformat()
        if self.updated_at:
            d['updated_at'] = self.updated_at.isoformat()
        return d

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        data = data.copy()
        data['priority'] = Priority(data['priority'])
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        if data.get('due_date'):
            data['due_date'] = datetime.fromisoformat(data['due_date'])
        if data.get('last_recurrence'):
            data['last_recurrence'] = datetime.fromisoformat(data['last_recurrence'])
        if data.get('updated_at'):
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        return cls(**data)
