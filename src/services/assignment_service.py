"""Task assignment service for delegation and ownership."""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class Assignment:
    """Task assignment model."""
    id: int
    task_id: int
    assigned_by: str
    assigned_to: str
    assigned_at: datetime = field(default_factory=datetime.now)
    accepted: bool = False
    completed: bool = False
    note: str = ""

    def to_dict(self):
        data = asdict(self)
        data['assigned_at'] = self.assigned_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['assigned_at'] = datetime.fromisoformat(data['assigned_at'])
        return Assignment(**data)


class AssignmentService:
    """Manage task assignments and delegation."""

    def __init__(self, storage_path: str = "data/assignments.json"):
        self._assignments: List[Assignment] = []
        self._storage_path = storage_path
        self._next_id = 1
        self._load()

    def _load(self):
        """Load assignments from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._assignments = [Assignment.from_dict(a) for a in data.get('assignments', [])]
                    self._next_id = data.get('next_id', 1)
            except:
                self._assignments = []

    def _save(self):
        """Save assignments to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'assignments': [a.to_dict() for a in self._assignments],
                'next_id': self._next_id
            }
            json.dump(data, f, indent=2)

    def assign_task(self, task_id: int, assigned_by: str, assigned_to: str, note: str = "") -> Assignment:
        """Assign task to user."""
        # Check if already assigned
        existing = next((a for a in self._assignments
                        if a.task_id == task_id and a.assigned_to == assigned_to
                        and not a.completed), None)

        if existing:
            return existing

        assignment = Assignment(
            id=self._next_id,
            task_id=task_id,
            assigned_by=assigned_by,
            assigned_to=assigned_to,
            note=note
        )

        self._assignments.append(assignment)
        self._next_id += 1
        self._save()

        return assignment

    def get_assignment(self, assignment_id: int) -> Optional[Assignment]:
        """Get assignment by ID."""
        return next((a for a in self._assignments if a.id == assignment_id), None)

    def get_task_assignments(self, task_id: int) -> List[Assignment]:
        """Get all assignments for a task."""
        return [a for a in self._assignments if a.task_id == task_id]

    def get_user_assignments(self, user_id: str, include_completed: bool = False) -> List[Assignment]:
        """Get assignments for user."""
        assignments = [a for a in self._assignments if a.assigned_to == user_id]

        if not include_completed:
            assignments = [a for a in assignments if not a.completed]

        assignments.sort(key=lambda a: a.assigned_at, reverse=True)
        return assignments

    def get_assigned_by_user(self, user_id: str) -> List[Assignment]:
        """Get tasks assigned by user."""
        assignments = [a for a in self._assignments if a.assigned_by == user_id]
        assignments.sort(key=lambda a: a.assigned_at, reverse=True)
        return assignments

    def accept_assignment(self, assignment_id: int, user_id: str) -> bool:
        """Accept task assignment."""
        assignment = self.get_assignment(assignment_id)
        if not assignment or assignment.assigned_to != user_id:
            return False

        assignment.accepted = True
        self._save()
        return True

    def complete_assignment(self, assignment_id: int) -> bool:
        """Mark assignment as completed."""
        assignment = self.get_assignment(assignment_id)
        if not assignment:
            return False

        assignment.completed = True
        self._save()
        return True

    def reassign_task(self, task_id: int, new_assignee: str, reassigned_by: str) -> Assignment:
        """Reassign task to different user."""
        # Complete old assignments
        old_assignments = [a for a in self._assignments
                          if a.task_id == task_id and not a.completed]

        for assignment in old_assignments:
            assignment.completed = True

        # Create new assignment
        new_assignment = self.assign_task(task_id, reassigned_by, new_assignee,
                                         note="Reassigned")

        self._save()
        return new_assignment

    def unassign_task(self, task_id: int, user_id: str) -> bool:
        """Remove assignment from user."""
        assignment = next((a for a in self._assignments
                          if a.task_id == task_id
                          and a.assigned_to == user_id
                          and not a.completed), None)

        if assignment:
            self._assignments.remove(assignment)
            self._save()
            return True

        return False

    def get_workload(self, user_id: str) -> Dict:
        """Get user's current workload."""
        active = self.get_user_assignments(user_id, include_completed=False)
        completed = [a for a in self._assignments
                    if a.assigned_to == user_id and a.completed]

        pending = len([a for a in active if not a.accepted])
        accepted = len([a for a in active if a.accepted])

        return {
            'user_id': user_id,
            'total_active': len(active),
            'pending_acceptance': pending,
            'accepted': accepted,
            'completed_total': len(completed),
            'assignments': active
        }

    def get_team_assignments(self, workspace_id: str = None) -> Dict:
        """Get assignment overview for team."""
        # Group by user
        user_assignments = {}

        for assignment in self._assignments:
            if not assignment.completed:
                user = assignment.assigned_to
                if user not in user_assignments:
                    user_assignments[user] = []
                user_assignments[user].append(assignment)

        return {
            'users': user_assignments,
            'total_assignments': len([a for a in self._assignments if not a.completed]),
            'users_count': len(user_assignments)
        }

    def get_overdue_assignments(self, task_manager) -> List[Dict]:
        """Get overdue assignments (requires task manager to check due dates)."""
        overdue = []

        for assignment in self._assignments:
            if assignment.completed:
                continue

            task = task_manager.get_task_by_id(assignment.task_id)
            if task and task.due_date:
                if task.due_date < datetime.now() and not task.is_completed:
                    overdue.append({
                        'assignment': assignment,
                        'task': task,
                        'days_overdue': (datetime.now() - task.due_date).days
                    })

        overdue.sort(key=lambda x: x['days_overdue'], reverse=True)
        return overdue

    def get_statistics(self, user_id: str = None) -> Dict:
        """Get assignment statistics."""
        if user_id:
            user_assignments = [a for a in self._assignments if a.assigned_to == user_id]
            assigned_by_user = [a for a in self._assignments if a.assigned_by == user_id]

            return {
                'received_total': len(user_assignments),
                'received_completed': len([a for a in user_assignments if a.completed]),
                'received_pending': len([a for a in user_assignments if not a.completed]),
                'assigned_to_others': len(assigned_by_user),
                'acceptance_rate': (len([a for a in user_assignments if a.accepted]) / len(user_assignments) * 100) if user_assignments else 0
            }
        else:
            return {
                'total_assignments': len(self._assignments),
                'active': len([a for a in self._assignments if not a.completed]),
                'completed': len([a for a in self._assignments if a.completed]),
                'unique_assignees': len(set(a.assigned_to for a in self._assignments)),
                'unique_assigners': len(set(a.assigned_by for a in self._assignments))
            }

    def get_delegation_report(self, user_id: str) -> Dict:
        """Get delegation report for manager."""
        delegated = self.get_assigned_by_user(user_id)

        # Group by assignee
        by_assignee = {}
        for assignment in delegated:
            assignee = assignment.assigned_to
            if assignee not in by_assignee:
                by_assignee[assignee] = {'total': 0, 'completed': 0, 'pending': 0}

            by_assignee[assignee]['total'] += 1
            if assignment.completed:
                by_assignee[assignee]['completed'] += 1
            else:
                by_assignee[assignee]['pending'] += 1

        return {
            'total_delegated': len(delegated),
            'by_assignee': by_assignee,
            'completion_rate': (len([a for a in delegated if a.completed]) / len(delegated) * 100) if delegated else 0
        }
