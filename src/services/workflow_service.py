"""Workflow automation service - IF-THIS-THEN-THAT rules engine."""
import json
import os
from typing import List, Dict, Callable
from datetime import datetime
from dataclasses import dataclass, asdict, field


@dataclass
class WorkflowRule:
    """Workflow automation rule."""
    id: int
    name: str
    enabled: bool = True
    trigger_type: str = "task_created"  # task_created, task_completed, task_overdue, time_based
    conditions: Dict = field(default_factory=dict)
    actions: List[Dict] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return WorkflowRule(**data)


class WorkflowService:
    """Automation engine for task workflows."""

    def __init__(self, storage_path: str = "data/workflows.json"):
        self._rules: List[WorkflowRule] = []
        self._storage_path = storage_path
        self._next_id = 1
        self._load()

    def _load(self):
        """Load workflow rules from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._rules = [WorkflowRule.from_dict(r) for r in data.get('rules', [])]
                    self._next_id = data.get('next_id', 1)
            except:
                self._rules = []

    def _save(self):
        """Save workflow rules to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'rules': [r.to_dict() for r in self._rules],
                'next_id': self._next_id
            }
            json.dump(data, f, indent=2)

    def create_rule(self, name: str, trigger_type: str, conditions: Dict, actions: List[Dict]) -> WorkflowRule:
        """Create a new workflow rule."""
        rule = WorkflowRule(
            id=self._next_id,
            name=name,
            trigger_type=trigger_type,
            conditions=conditions,
            actions=actions
        )

        self._rules.append(rule)
        self._next_id += 1
        self._save()

        return rule

    def get_rule(self, rule_id: int) -> WorkflowRule:
        """Get rule by ID."""
        return next((r for r in self._rules if r.id == rule_id), None)

    def list_rules(self, enabled_only: bool = False) -> List[WorkflowRule]:
        """List all workflow rules."""
        if enabled_only:
            return [r for r in self._rules if r.enabled]
        return self._rules

    def toggle_rule(self, rule_id: int) -> bool:
        """Enable/disable a workflow rule."""
        rule = self.get_rule(rule_id)
        if rule:
            rule.enabled = not rule.enabled
            self._save()
            return True
        return False

    def delete_rule(self, rule_id: int) -> bool:
        """Delete a workflow rule."""
        rule = self.get_rule(rule_id)
        if rule:
            self._rules.remove(rule)
            self._save()
            return True
        return False

    def execute_trigger(self, trigger_type: str, context: Dict, task_manager) -> List[Dict]:
        """Execute workflow rules for a trigger."""
        executed_actions = []

        # Get enabled rules for this trigger
        matching_rules = [r for r in self._rules if r.enabled and r.trigger_type == trigger_type]

        for rule in matching_rules:
            # Check if conditions match
            if self._check_conditions(rule.conditions, context):
                # Execute actions
                for action in rule.actions:
                    result = self._execute_action(action, context, task_manager)
                    executed_actions.append({
                        'rule': rule.name,
                        'action': action['type'],
                        'result': result
                    })

        return executed_actions

    def _check_conditions(self, conditions: Dict, context: Dict) -> bool:
        """Check if workflow conditions are met."""
        if not conditions:
            return True  # No conditions = always match

        # Check priority condition
        if 'priority' in conditions:
            if context.get('priority') != conditions['priority']:
                return False

        # Check category condition
        if 'category' in conditions:
            if context.get('category') != conditions['category']:
                return False

        # Check tag condition
        if 'has_tag' in conditions:
            task_tags = context.get('tags', [])
            if conditions['has_tag'] not in task_tags:
                return False

        # Check completion status
        if 'is_completed' in conditions:
            if context.get('is_completed') != conditions['is_completed']:
                return False

        return True

    def _execute_action(self, action: Dict, context: Dict, task_manager) -> str:
        """Execute a workflow action."""
        action_type = action['type']

        try:
            if action_type == 'add_tag':
                task_id = context.get('task_id')
                tag = action.get('tag')
                if task_id and tag:
                    task = task_manager.get_task_by_id(task_id)
                    if task and tag not in task.tags:
                        task.tags.append(tag)
                        task_manager._save()
                        return f"Added tag: {tag}"

            elif action_type == 'change_priority':
                task_id = context.get('task_id')
                priority = action.get('priority')
                if task_id and priority:
                    from models.task import Priority
                    task_manager.update_task(task_id, priority=Priority[priority.upper()])
                    return f"Changed priority to: {priority}"

            elif action_type == 'send_notification':
                message = action.get('message', 'Workflow triggered')
                # Would integrate with notification service
                return f"Notification: {message}"

            elif action_type == 'create_task':
                description = action.get('description')
                if description:
                    from models.task import Priority
                    priority = Priority[action.get('priority', 'MEDIUM').upper()]
                    task_manager.add_task(description, priority=priority)
                    return f"Created task: {description}"

            elif action_type == 'set_due_date':
                task_id = context.get('task_id')
                days = action.get('days_from_now', 1)
                if task_id:
                    from datetime import timedelta
                    due_date = datetime.now() + timedelta(days=days)
                    task_manager.update_task(task_id, due_date=due_date)
                    return f"Set due date to {days} days from now"

            return "Action executed"

        except Exception as e:
            return f"Error: {str(e)}"

    def get_preset_workflows(self) -> List[Dict]:
        """Get preset workflow templates."""
        return [
            {
                "name": "Auto-tag urgent tasks",
                "trigger": "task_created",
                "conditions": {"priority": "High"},
                "actions": [{"type": "add_tag", "tag": "urgent"}]
            },
            {
                "name": "Set due date for work tasks",
                "trigger": "task_created",
                "conditions": {"category": "Work"},
                "actions": [{"type": "set_due_date", "days_from_now": 3}]
            },
            {
                "name": "Create follow-up task",
                "trigger": "task_completed",
                "conditions": {"has_tag": "recurring"},
                "actions": [{"type": "create_task", "description": "Review completed task"}]
            },
            {
                "name": "Elevate overdue priority",
                "trigger": "task_overdue",
                "conditions": {},
                "actions": [{"type": "change_priority", "priority": "High"}]
            }
        ]
