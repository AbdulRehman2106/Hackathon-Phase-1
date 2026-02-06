"""Chat platform integration (Slack, Discord, Teams)."""
import json
import os
from typing import Dict, List, Optional
from datetime import datetime


class ChatIntegrationService:
    """
    Chat platform integration service.

    Supports: Slack, Discord, Microsoft Teams

    Note: This is a demonstration implementation.
    For production:
    - Slack: pip install slack-sdk
    - Discord: pip install discord.py
    - Teams: pip install pymsteams
    """

    def __init__(self, storage_path: str = "data/chat_config.json"):
        self._storage_path = storage_path
        self._webhooks: Dict[str, str] = {}
        self._bot_tokens: Dict[str, str] = {}
        self._load()

    def _load(self):
        """Load chat configuration."""
        if os.path.exists(self._storage_path):
            try:
                with open(self._storage_path, 'r') as f:
                    data = json.load(f)
                    self._webhooks = data.get('webhooks', {})
                    self._bot_tokens = data.get('bot_tokens', {})
            except:
                self._webhooks = {}
                self._bot_tokens = {}

    def _save(self):
        """Save chat configuration."""
        os.makedirs(os.path.dirname(self._storage_path), exist_ok=True)
        with open(self._storage_path, 'w') as f:
            data = {
                'webhooks': self._webhooks,
                'bot_tokens': self._bot_tokens
            }
            json.dump(data, f, indent=2)

    def set_webhook(self, platform: str, webhook_url: str):
        """Set webhook URL for platform."""
        self._webhooks[platform] = webhook_url
        self._save()

    def set_bot_token(self, platform: str, token: str):
        """Set bot token for platform."""
        self._bot_tokens[platform] = token
        self._save()

    def send_slack_message(self, message: str, channel: str = None) -> Dict:
        """
        Send message to Slack.

        Production implementation:
        from slack_sdk import WebClient
        client = WebClient(token=self._bot_tokens['slack'])
        response = client.chat_postMessage(
            channel=channel or '#general',
            text=message
        )
        return {'success': True, 'ts': response['ts']}
        """
        if 'slack' not in self._webhooks:
            return {'success': False, 'message': 'Slack webhook not configured'}

        return {
            'success': True,
            'message': 'Message would be sent in production',
            'platform': 'slack',
            'content': message
        }

    def send_discord_message(self, message: str, channel_id: str = None) -> Dict:
        """
        Send message to Discord.

        Production implementation:
        import discord
        client = discord.Client()
        await client.wait_until_ready()
        channel = client.get_channel(int(channel_id))
        await channel.send(message)
        """
        if 'discord' not in self._webhooks:
            return {'success': False, 'message': 'Discord webhook not configured'}

        return {
            'success': True,
            'message': 'Message would be sent in production',
            'platform': 'discord',
            'content': message
        }

    def format_task_notification(self, task, action: str = 'created') -> str:
        """Format task as chat notification."""
        emoji_map = {
            'created': '✨',
            'completed': '✅',
            'updated': '🔄',
            'assigned': '📋'
        }

        emoji = emoji_map.get(action, '📌')

        message = f"{emoji} **Task {action.title()}**\n\n"
        message += f"**#{task.id}:** {task.description}\n"
        message += f"**Priority:** {task.priority.value}\n"
        message += f"**Category:** {task.category}\n"

        if task.due_date:
            message += f"**Due:** {task.due_date.strftime('%Y-%m-%d')}\n"

        return message

    def send_task_notification(self, task, action: str, platform: str = 'slack') -> Dict:
        """Send task notification to chat platform."""
        message = self.format_task_notification(task, action)

        if platform == 'slack':
            return self.send_slack_message(message)
        elif platform == 'discord':
            return self.send_discord_message(message)
        else:
            return {'success': False, 'message': f'Platform {platform} not supported'}

    def send_daily_digest(self, tasks: List, platform: str = 'slack') -> Dict:
        """Send daily task digest."""
        pending = [t for t in tasks if not t.is_completed]
        completed_today = [t for t in tasks if t.is_completed]  # Filter by date in production

        message = "📊 **Daily Task Digest**\n\n"
        message += f"✅ Completed: {len(completed_today)}\n"
        message += f"⏳ Pending: {len(pending)}\n\n"

        if pending[:5]:
            message += "**Top Priorities:**\n"
            for task in pending[:5]:
                message += f"• {task.description}\n"

        if platform == 'slack':
            return self.send_slack_message(message)
        elif platform == 'discord':
            return self.send_discord_message(message)

        return {'success': False}

    def get_bot_commands(self) -> List[str]:
        """Get list of supported bot commands."""
        return [
            "/todo add [description]",
            "/todo list",
            "/todo list pending",
            "/todo list completed",
            "/todo complete [task_id]",
            "/todo delete [task_id]",
            "/todo stats",
            "/todo help"
        ]

    def parse_bot_command(self, command: str) -> Optional[Dict]:
        """Parse bot command."""
        command = command.strip().lower()

        if not command.startswith('/todo'):
            return None

        parts = command.split()

        if len(parts) < 2:
            return {'action': 'help'}

        action = parts[1]

        if action == 'add':
            description = ' '.join(parts[2:])
            return {'action': 'add', 'description': description}

        elif action == 'list':
            filter_type = parts[2] if len(parts) > 2 else 'all'
            return {'action': 'list', 'filter': filter_type}

        elif action == 'complete':
            task_id = int(parts[2]) if len(parts) > 2 else None
            return {'action': 'complete', 'task_id': task_id}

        elif action == 'delete':
            task_id = int(parts[2]) if len(parts) > 2 else None
            return {'action': 'delete', 'task_id': task_id}

        elif action == 'stats':
            return {'action': 'stats'}

        elif action == 'help':
            return {'action': 'help'}

        return None

    def is_configured(self, platform: str) -> bool:
        """Check if platform is configured."""
        return platform in self._webhooks or platform in self._bot_tokens

    def get_configuration_instructions(self, platform: str) -> str:
        """Get setup instructions for platform."""
        instructions = {
            'slack': """
Slack Setup:
1. Go to api.slack.com/apps
2. Create New App
3. Add Incoming Webhook
4. Copy Webhook URL
5. Set in Todo CLI: T > Configure > Slack
            """,
            'discord': """
Discord Setup:
1. Go to Discord Server Settings
2. Integrations > Webhooks
3. Create Webhook
4. Copy Webhook URL
5. Set in Todo CLI: T > Configure > Discord
            """,
            'teams': """
Microsoft Teams Setup:
1. Go to Teams Channel
2. Connectors > Incoming Webhook
3. Configure webhook
4. Copy URL
5. Set in Todo CLI: T > Configure > Teams
            """
        }

        return instructions.get(platform, "Platform not supported")


# Production-ready Slack Bot Example:
"""
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

class SlackBot:
    def __init__(self, token: str):
        self.client = WebClient(token=token)

    def send_message(self, channel: str, text: str):
        try:
            response = self.client.chat_postMessage(
                channel=channel,
                text=text
            )
            return response
        except SlackApiError as e:
            print(f"Error: {e.response['error']}")

    def listen_for_commands(self):
        from slack_sdk.socket_mode import SocketModeClient
        from slack_sdk.socket_mode.response import SocketModeResponse

        client = SocketModeClient(
            app_token=self.app_token,
            web_client=self.client
        )

        def process_command(client: SocketModeClient, req):
            if req.type == "slash_commands":
                command = req.payload["command"]
                # Parse and execute Todo CLI command
                # Return response
                client.send_socket_mode_response(
                    SocketModeResponse(envelope_id=req.envelope_id)
                )

        client.socket_mode_request_listeners.append(process_command)
        client.connect()
"""
