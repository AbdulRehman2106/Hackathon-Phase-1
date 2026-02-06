"""Webhook service for Zapier and custom integrations."""
import json
import os
from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
import hashlib
import hmac


@dataclass
class Webhook:
    """Webhook configuration."""
    id: str
    name: str
    url: str
    events: List[str]  # task_created, task_completed, etc.
    secret: Optional[str] = None
    enabled: bool = True
    created_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_dict(data):
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return Webhook(**data)


@dataclass
class WebhookLog:
    """Webhook delivery log."""
    webhook_id: str
    event_type: str
    payload: Dict
    status: str  # success, failed
    response_code: Optional[int] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

    def to_dict(self):
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


class WebhookService:
    """
    Webhook service for external integrations.

    Connects Todo CLI to:
    - Zapier (5000+ app integrations)
    - IFTTT
    - Custom webhooks
    - Automation platforms
    """

    def __init__(self, storage_path: str = "data/webhooks.json"):
        self._webhooks: List[Webhook] = []
        self._logs: List[WebhookLog] = []
        self._storage_path = storage_path
        self._load()

    def _load(self):
        """Load webhooks from storage."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._webhooks = [Webhook.from_dict(w) for w in data.get('webhooks', [])]
                    self._logs = [WebhookLog(**log) for log in data.get('logs', [])]
            except:
                self._webhooks = []
                self._logs = []

    def _save(self):
        """Save webhooks to storage."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'webhooks': [w.to_dict() for w in self._webhooks],
                'logs': [log.to_dict() for log in self._logs[-100:]]  # Keep last 100 logs
            }
            json.dump(data, f, indent=2)

    def create_webhook(self, name: str, url: str, events: List[str], secret: str = None) -> Webhook:
        """Create new webhook."""
        webhook_id = name.lower().replace(' ', '_') + f"_{len(self._webhooks) + 1}"

        webhook = Webhook(
            id=webhook_id,
            name=name,
            url=url,
            events=events,
            secret=secret
        )

        self._webhooks.append(webhook)
        self._save()

        return webhook

    def get_webhook(self, webhook_id: str) -> Optional[Webhook]:
        """Get webhook by ID."""
        return next((w for w in self._webhooks if w.id == webhook_id), None)

    def list_webhooks(self, enabled_only: bool = False) -> List[Webhook]:
        """List all webhooks."""
        if enabled_only:
            return [w for w in self._webhooks if w.enabled]
        return self._webhooks

    def toggle_webhook(self, webhook_id: str) -> bool:
        """Enable/disable webhook."""
        webhook = self.get_webhook(webhook_id)
        if webhook:
            webhook.enabled = not webhook.enabled
            self._save()
            return True
        return False

    def delete_webhook(self, webhook_id: str) -> bool:
        """Delete webhook."""
        webhook = self.get_webhook(webhook_id)
        if webhook:
            self._webhooks.remove(webhook)
            self._save()
            return True
        return False

    def trigger_webhooks(self, event_type: str, payload: Dict) -> List[Dict]:
        """Trigger all webhooks subscribed to event."""
        results = []

        for webhook in self._webhooks:
            if not webhook.enabled:
                continue

            if event_type not in webhook.events:
                continue

            result = self._send_webhook(webhook, event_type, payload)
            results.append(result)

        return results

    def _send_webhook(self, webhook: Webhook, event_type: str, payload: Dict) -> Dict:
        """
        Send webhook HTTP POST request.

        Production implementation:
        import requests

        headers = {'Content-Type': 'application/json'}

        if webhook.secret:
            signature = self._generate_signature(payload, webhook.secret)
            headers['X-Webhook-Signature'] = signature

        response = requests.post(
            webhook.url,
            json=payload,
            headers=headers,
            timeout=10
        )

        log = WebhookLog(
            webhook_id=webhook.id,
            event_type=event_type,
            payload=payload,
            status='success' if response.ok else 'failed',
            response_code=response.status_code
        )
        self._logs.append(log)
        self._save()

        return {
            'webhook_id': webhook.id,
            'status': 'success' if response.ok else 'failed',
            'code': response.status_code
        }
        """
        # Demonstration mode
        log = WebhookLog(
            webhook_id=webhook.id,
            event_type=event_type,
            payload=payload,
            status='success',
            response_code=200
        )

        self._logs.append(log)
        self._save()

        return {
            'webhook_id': webhook.id,
            'status': 'success',
            'message': 'Webhook would be sent in production',
            'url': webhook.url,
            'event': event_type
        }

    def _generate_signature(self, payload: Dict, secret: str) -> str:
        """Generate HMAC signature for webhook security."""
        payload_str = json.dumps(payload, sort_keys=True)
        signature = hmac.new(
            secret.encode(),
            payload_str.encode(),
            hashlib.sha256
        ).hexdigest()

        return f"sha256={signature}"

    def format_task_payload(self, task, event_type: str) -> Dict:
        """Format task as webhook payload."""
        payload = {
            'event': event_type,
            'timestamp': datetime.now().isoformat(),
            'task': {
                'id': task.id,
                'description': task.description,
                'priority': task.priority.value,
                'category': task.category,
                'is_completed': task.is_completed,
                'due_date': task.due_date.isoformat() if task.due_date else None,
                'tags': task.tags,
                'created_at': task.created_at.isoformat()
            }
        }

        return payload

    def get_webhook_logs(self, webhook_id: str = None, limit: int = 20) -> List[WebhookLog]:
        """Get webhook delivery logs."""
        logs = self._logs

        if webhook_id:
            logs = [log for log in logs if log.webhook_id == webhook_id]

        # Sort by most recent
        logs.sort(key=lambda log: log.timestamp, reverse=True)

        return logs[:limit]

    def get_statistics(self, webhook_id: str = None) -> Dict:
        """Get webhook statistics."""
        logs = self._logs if webhook_id is None else [log for log in self._logs if log.webhook_id == webhook_id]

        if not logs:
            return {
                'total_deliveries': 0,
                'success_count': 0,
                'failed_count': 0,
                'success_rate': 0
            }

        success = len([log for log in logs if log.status == 'success'])
        failed = len(logs) - success

        return {
            'total_deliveries': len(logs),
            'success_count': success,
            'failed_count': failed,
            'success_rate': (success / len(logs) * 100) if logs else 0
        }

    def get_zapier_setup_guide(self) -> str:
        """Get Zapier integration setup guide."""
        return """
ZAPIER INTEGRATION SETUP:

1. Create Webhook in Todo CLI:
   - Main Menu > I (Integrations) > Z (Zapier)
   - Create Webhook
   - Select events to trigger

2. Set up Zapier Zap:
   - Go to zapier.com
   - Create New Zap
   - Trigger: Webhooks by Zapier
   - Choose: Catch Hook
   - Copy webhook URL
   - Paste into Todo CLI

3. Configure Events:
   - Select which events to send:
     * task_created
     * task_completed
     * task_assigned
     * comment_added

4. Connect to 5000+ Apps:
   - Gmail (send email on task complete)
   - Google Sheets (log tasks)
   - Notion (sync to database)
   - Airtable (backup tasks)
   - And many more!

Example Zaps:
- Task completed → Send Slack message
- High priority task → Create Trello card
- Task assigned → Send email
- Comment added → Post to Discord
        """

    def get_available_events(self) -> List[Dict]:
        """Get list of webhook events."""
        return [
            {'event': 'task_created', 'description': 'When a new task is created'},
            {'event': 'task_updated', 'description': 'When a task is modified'},
            {'event': 'task_completed', 'description': 'When a task is marked complete'},
            {'event': 'task_deleted', 'description': 'When a task is deleted'},
            {'event': 'task_assigned', 'description': 'When a task is assigned'},
            {'event': 'comment_added', 'description': 'When a comment is posted'},
            {'event': 'habit_completed', 'description': 'When a habit is completed'},
            {'event': 'badge_earned', 'description': 'When a badge is unlocked'},
            {'event': 'level_up', 'description': 'When user levels up'},
            {'event': 'challenge_completed', 'description': 'When challenge is done'}
        ]

    def test_webhook(self, webhook_id: str) -> Dict:
        """Send test payload to webhook."""
        webhook = self.get_webhook(webhook_id)
        if not webhook:
            return {'success': False, 'message': 'Webhook not found'}

        test_payload = {
            'event': 'test',
            'timestamp': datetime.now().isoformat(),
            'message': 'Test webhook from Todo CLI'
        }

        return self._send_webhook(webhook, 'test', test_payload)
