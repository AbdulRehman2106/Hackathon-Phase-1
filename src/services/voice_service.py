"""Voice command service for hands-free task management."""
import sys
from typing import Optional, Dict

try:
    import speech_recognition as sr
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False


class VoiceService:
    """Handle voice recognition for task commands."""

    def __init__(self):
        if VOICE_AVAILABLE:
            self.recognizer = sr.Recognizer()
        else:
            self.recognizer = None

    def is_available(self) -> bool:
        """Check if voice recognition is available."""
        return VOICE_AVAILABLE and self.recognizer is not None

    def listen_for_command(self, timeout: int = 5) -> Optional[str]:
        """Listen for voice command and return transcribed text."""
        if not self.is_available():
            return None

        try:
            with sr.Microphone() as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                # Listen for audio
                audio = self.recognizer.listen(source, timeout=timeout)

                # Recognize speech using Google Speech Recognition
                try:
                    text = self.recognizer.recognize_google(audio)
                    return text.lower()
                except sr.UnknownValueError:
                    return None
                except sr.RequestError:
                    return None

        except Exception:
            return None

    def parse_voice_command(self, text: str) -> Optional[Dict]:
        """Parse voice command into action and parameters."""
        if not text:
            return None

        text = text.lower().strip()

        # Add task command
        if text.startswith("add task") or text.startswith("create task"):
            description = text.replace("add task", "").replace("create task", "").strip()
            return {
                "action": "add_task",
                "description": description,
                "priority": "Medium"
            }

        # List tasks
        if "list" in text or "show" in text:
            if "all" in text:
                return {"action": "list_all"}
            elif "pending" in text:
                return {"action": "list_pending"}
            elif "completed" in text or "done" in text:
                return {"action": "list_completed"}
            return {"action": "list_all"}

        # Complete task
        if "complete" in text or "finish" in text or "done" in text:
            # Try to extract task ID
            words = text.split()
            for word in words:
                if word.isdigit():
                    return {
                        "action": "complete_task",
                        "task_id": int(word)
                    }
            return {"action": "unknown"}

        # Delete task
        if "delete" in text or "remove" in text:
            words = text.split()
            for word in words:
                if word.isdigit():
                    return {
                        "action": "delete_task",
                        "task_id": int(word)
                    }
            return {"action": "unknown"}

        # Show stats/dashboard
        if "stats" in text or "dashboard" in text or "analytics" in text:
            return {"action": "show_stats"}

        # Exit/quit
        if "exit" in text or "quit" in text or "close" in text:
            return {"action": "exit"}

        # Unknown command
        return {"action": "unknown", "text": text}

    def get_supported_commands(self) -> list:
        """Return list of supported voice commands."""
        return [
            "Add task [description]",
            "Create task [description]",
            "List all tasks",
            "List pending tasks",
            "List completed tasks",
            "Complete task [number]",
            "Delete task [number]",
            "Show stats",
            "Show dashboard",
            "Exit"
        ]
