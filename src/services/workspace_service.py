"""Team workspace service for collaborative task management."""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class Workspace:
    """Team workspace model."""
    id: str
    name: str
    description: str
    owner_id: str
    members: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    settings: Dict = field(default_factory=dict)

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return Workspace(**data)


@dataclass
class TeamInvite:
    """Team invitation model."""
    id: int
    workspace_id: str
    from_user: str
    to_user: str
    status: str  # pending, accepted, rejected
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return TeamInvite(**data)


class WorkspaceService:
    """Manage team workspaces and collaboration."""

    def __init__(self, storage_path: str = "data/workspaces.json"):
        self._workspaces: List[Workspace] = []
        self._invites: List[TeamInvite] = []
        self._storage_path = storage_path
        self._next_invite_id = 1
        self._load()

    def _load(self):
        """Load workspaces from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._workspaces = [Workspace.from_dict(w) for w in data.get('workspaces', [])]
                    self._invites = [TeamInvite.from_dict(i) for i in data.get('invites', [])]
                    self._next_invite_id = data.get('next_invite_id', 1)
            except:
                self._workspaces = []
                self._invites = []

    def _save(self):
        """Save workspaces to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'workspaces': [w.to_dict() for w in self._workspaces],
                'invites': [i.to_dict() for i in self._invites],
                'next_invite_id': self._next_invite_id
            }
            json.dump(data, f, indent=2)

    def create_workspace(self, name: str, description: str, owner_id: str) -> Workspace:
        """Create a new workspace."""
        workspace_id = name.lower().replace(" ", "-") + f"-{len(self._workspaces) + 1}"

        workspace = Workspace(
            id=workspace_id,
            name=name,
            description=description,
            owner_id=owner_id,
            members=[owner_id]
        )

        self._workspaces.append(workspace)
        self._save()

        return workspace

    def get_workspace(self, workspace_id: str) -> Optional[Workspace]:
        """Get workspace by ID."""
        return next((w for w in self._workspaces if w.id == workspace_id), None)

    def list_workspaces(self, user_id: str = None) -> List[Workspace]:
        """List all workspaces (optionally filtered by user)."""
        if user_id:
            return [w for w in self._workspaces if user_id in w.members]
        return self._workspaces

    def add_member(self, workspace_id: str, user_id: str) -> bool:
        """Add member to workspace."""
        workspace = self.get_workspace(workspace_id)
        if workspace and user_id not in workspace.members:
            workspace.members.append(user_id)
            self._save()
            return True
        return False

    def remove_member(self, workspace_id: str, user_id: str) -> bool:
        """Remove member from workspace."""
        workspace = self.get_workspace(workspace_id)
        if workspace and user_id in workspace.members and user_id != workspace.owner_id:
            workspace.members.remove(user_id)
            self._save()
            return True
        return False

    def is_member(self, workspace_id: str, user_id: str) -> bool:
        """Check if user is member of workspace."""
        workspace = self.get_workspace(workspace_id)
        return workspace and user_id in workspace.members

    def is_owner(self, workspace_id: str, user_id: str) -> bool:
        """Check if user is owner of workspace."""
        workspace = self.get_workspace(workspace_id)
        return workspace and workspace.owner_id == user_id

    def invite_user(self, workspace_id: str, from_user: str, to_user: str) -> Optional[TeamInvite]:
        """Send invitation to user."""
        workspace = self.get_workspace(workspace_id)
        if not workspace or from_user not in workspace.members:
            return None

        # Check if already invited
        existing = next((i for i in self._invites
                        if i.workspace_id == workspace_id
                        and i.to_user == to_user
                        and i.status == 'pending'), None)
        if existing:
            return existing

        invite = TeamInvite(
            id=self._next_invite_id,
            workspace_id=workspace_id,
            from_user=from_user,
            to_user=to_user,
            status='pending'
        )

        self._invites.append(invite)
        self._next_invite_id += 1
        self._save()

        return invite

    def get_pending_invites(self, user_id: str) -> List[TeamInvite]:
        """Get pending invitations for user."""
        return [i for i in self._invites if i.to_user == user_id and i.status == 'pending']

    def accept_invite(self, invite_id: int) -> bool:
        """Accept workspace invitation."""
        invite = next((i for i in self._invites if i.id == invite_id), None)
        if not invite or invite.status != 'pending':
            return False

        invite.status = 'accepted'
        self.add_member(invite.workspace_id, invite.to_user)
        self._save()

        return True

    def reject_invite(self, invite_id: int) -> bool:
        """Reject workspace invitation."""
        invite = next((i for i in self._invites if i.id == invite_id), None)
        if not invite or invite.status != 'pending':
            return False

        invite.status = 'rejected'
        self._save()

        return True

    def get_workspace_stats(self, workspace_id: str) -> Dict:
        """Get workspace statistics."""
        workspace = self.get_workspace(workspace_id)
        if not workspace:
            return {}

        return {
            'name': workspace.name,
            'owner': workspace.owner_id,
            'member_count': len(workspace.members),
            'members': workspace.members,
            'created': workspace.created_at.strftime('%Y-%m-%d')
        }

    def update_workspace(self, workspace_id: str, name: str = None, description: str = None) -> bool:
        """Update workspace details."""
        workspace = self.get_workspace(workspace_id)
        if not workspace:
            return False

        if name:
            workspace.name = name
        if description:
            workspace.description = description

        self._save()
        return True

    def delete_workspace(self, workspace_id: str, user_id: str) -> bool:
        """Delete workspace (owner only)."""
        workspace = self.get_workspace(workspace_id)
        if not workspace or workspace.owner_id != user_id:
            return False

        self._workspaces.remove(workspace)

        # Remove related invites
        self._invites = [i for i in self._invites if i.workspace_id != workspace_id]

        self._save()
        return True

    def get_shared_tasks_path(self, workspace_id: str) -> str:
        """Get shared tasks file path for workspace."""
        return f"data/workspaces/{workspace_id}_tasks.json"

    def transfer_ownership(self, workspace_id: str, current_owner: str, new_owner: str) -> bool:
        """Transfer workspace ownership."""
        workspace = self.get_workspace(workspace_id)
        if not workspace or workspace.owner_id != current_owner:
            return False

        if new_owner not in workspace.members:
            return False

        workspace.owner_id = new_owner
        self._save()
        return True
