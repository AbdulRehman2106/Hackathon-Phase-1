"""Real-time sync service for live collaboration (simplified version)."""
import json
import os
from datetime import datetime
from typing import List, Dict, Callable
from dataclasses import dataclass, asdict


@dataclass
class SyncEvent:
    """Real-time sync event."""
    event_type: str  # task_created, task_updated, comment_added, etc.
    user_id: str
    workspace_id: str
    data: Dict
    timestamp: datetime

    def to_dict(self):
        return {
            **asdict(self),
            'timestamp': self.timestamp.isoformat()
        }


class RealtimeService:
    """
    Simplified real-time sync service.

    Note: This is a file-based implementation for demonstration.
    In production, you would use WebSockets (socket.io) or similar.
    """

    def __init__(self, sync_path: str = "data/sync_events.json"):
        self._sync_path = sync_path
        self._listeners: Dict[str, List[Callable]] = {}
        self._last_sync: datetime = datetime.now()

    def publish_event(self, event_type: str, user_id: str, workspace_id: str, data: Dict):
        """Publish a sync event."""
        event = SyncEvent(
            event_type=event_type,
            user_id=user_id,
            workspace_id=workspace_id,
            data=data,
            timestamp=datetime.now()
        )

        # Save to sync file
        self._append_event(event)

        # Notify local listeners
        self._notify_listeners(event_type, event)

    def _append_event(self, event: SyncEvent):
        """Append event to sync file."""
        os.makedirs(os.path.dirname(self._sync_path), exist_ok=True)

        events = []
        if os.path.exists(self._sync_path):
            try:
                with open(self._sync_path, 'r') as f:
                    events = json.load(f)
            except:
                events = []

        events.append(event.to_dict())

        # Keep only last 1000 events
        events = events[-1000:]

        with open(self._sync_path, 'w') as f:
            json.dump(events, f, indent=2)

    def poll_updates(self, workspace_id: str, since: datetime = None) -> List[Dict]:
        """Poll for new events since timestamp."""
        if not os.path.exists(self._sync_path):
            return []

        try:
            with open(self._sync_path, 'r') as f:
                events = json.load(f)
        except:
            return []

        # Filter by workspace and timestamp
        filtered_events = []
        for event_dict in events:
            if event_dict.get('workspace_id') == workspace_id:
                event_time = datetime.fromisoformat(event_dict['timestamp'])

                if since is None or event_time > since:
                    filtered_events.append(event_dict)

        return filtered_events

    def subscribe(self, event_type: str, callback: Callable):
        """Subscribe to event type."""
        if event_type not in self._listeners:
            self._listeners[event_type] = []

        self._listeners[event_type].append(callback)

    def _notify_listeners(self, event_type: str, event: SyncEvent):
        """Notify subscribed listeners."""
        if event_type in self._listeners:
            for callback in self._listeners[event_type]:
                try:
                    callback(event)
                except:
                    pass

    def get_live_status(self, workspace_id: str) -> Dict:
        """Get current live collaboration status."""
        recent_events = self.poll_updates(workspace_id, datetime.now())

        # Count active users (users with events in last 5 minutes)
        from collections import Counter
        from datetime import timedelta

        five_min_ago = datetime.now() - timedelta(minutes=5)
        recent_users = []

        for event_dict in recent_events:
            event_time = datetime.fromisoformat(event_dict['timestamp'])
            if event_time > five_min_ago:
                recent_users.append(event_dict['user_id'])

        active_users = len(set(recent_users))

        return {
            'workspace_id': workspace_id,
            'active_users': active_users,
            'recent_events': len(recent_events),
            'last_activity': recent_events[-1]['timestamp'] if recent_events else None
        }

    def broadcast_task_update(self, task_id: int, user_id: str, workspace_id: str, changes: Dict):
        """Broadcast task update to workspace."""
        self.publish_event(
            event_type='task_updated',
            user_id=user_id,
            workspace_id=workspace_id,
            data={
                'task_id': task_id,
                'changes': changes
            }
        )

    def broadcast_comment(self, comment_id: int, task_id: int, user_id: str, workspace_id: str):
        """Broadcast new comment."""
        self.publish_event(
            event_type='comment_added',
            user_id=user_id,
            workspace_id=workspace_id,
            data={
                'comment_id': comment_id,
                'task_id': task_id
            }
        )

    def broadcast_assignment(self, task_id: int, assigned_to: str, assigned_by: str, workspace_id: str):
        """Broadcast task assignment."""
        self.publish_event(
            event_type='task_assigned',
            user_id=assigned_by,
            workspace_id=workspace_id,
            data={
                'task_id': task_id,
                'assigned_to': assigned_to
            }
        )

    def get_sync_log(self, workspace_id: str, limit: int = 50) -> List[Dict]:
        """Get recent sync events log."""
        events = self.poll_updates(workspace_id)
        events.reverse()  # Most recent first
        return events[:limit]

    def clear_old_events(self, days: int = 7):
        """Clear sync events older than N days."""
        if not os.path.exists(self._sync_path):
            return 0

        try:
            with open(self._sync_path, 'r') as f:
                events = json.load(f)
        except:
            return 0

        from datetime import timedelta
        cutoff = datetime.now() - timedelta(days=days)

        filtered = []
        for event_dict in events:
            event_time = datetime.fromisoformat(event_dict['timestamp'])
            if event_time > cutoff:
                filtered.append(event_dict)

        removed = len(events) - len(filtered)

        with open(self._sync_path, 'w') as f:
            json.dump(filtered, f, indent=2)

        return removed

    def get_user_presence(self, workspace_id: str) -> List[Dict]:
        """Get list of recently active users."""
        from datetime import timedelta
        from collections import defaultdict

        recent_cutoff = datetime.now() - timedelta(minutes=10)
        events = self.poll_updates(workspace_id)

        # Track last activity per user
        user_activity = defaultdict(lambda: None)

        for event_dict in events:
            event_time = datetime.fromisoformat(event_dict['timestamp'])
            if event_time > recent_cutoff:
                user_id = event_dict['user_id']
                if user_activity[user_id] is None or event_time > user_activity[user_id]:
                    user_activity[user_id] = event_time

        # Format presence list
        presence = []
        for user_id, last_seen in user_activity.items():
            if last_seen:
                presence.append({
                    'user_id': user_id,
                    'last_seen': last_seen.isoformat(),
                    'status': 'active' if (datetime.now() - last_seen).seconds < 300 else 'idle'
                })

        presence.sort(key=lambda x: x['last_seen'], reverse=True)
        return presence


# WebSocket server stub (for documentation purposes)
"""
Production WebSocket Implementation (socket.io):

from socketio import AsyncServer, ASGIApp
import uvicorn

sio = AsyncServer(async_mode='asgi', cors_allowed_origins='*')
app = ASGIApp(sio)

@sio.event
async def connect(sid, environ):
    print(f'Client {sid} connected')

@sio.event
async def join_workspace(sid, workspace_id):
    sio.enter_room(sid, workspace_id)
    await sio.emit('joined', {'workspace_id': workspace_id}, room=sid)

@sio.event
async def task_update(sid, data):
    workspace_id = data['workspace_id']
    await sio.emit('task_updated', data, room=workspace_id, skip_sid=sid)

@sio.event
async def disconnect(sid):
    print(f'Client {sid} disconnected')

if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=5000)
"""
