"""AI-powered task suggestions and smart features."""
import random
from typing import List, Dict
from datetime import datetime, timedelta
from collections import Counter


class AIService:
    """AI-powered intelligent task management."""

    # Task patterns and suggestions
    TASK_PATTERNS = {
        "work": ["meeting", "report", "email", "presentation", "code", "deploy", "review"],
        "personal": ["gym", "shopping", "call", "appointment", "payment", "cleaning"],
        "urgent": ["asap", "urgent", "critical", "important", "emergency"],
        "routine": ["daily", "weekly", "monthly", "check", "update", "backup"]
    }

    PRIORITY_KEYWORDS = {
        "high": ["urgent", "critical", "asap", "important", "emergency", "deadline"],
        "medium": ["should", "need", "want", "plan", "schedule"],
        "low": ["maybe", "sometime", "eventually", "consider", "think"]
    }

    CATEGORY_SUGGESTIONS = {
        "work": ["meeting", "email", "code", "deploy", "review", "report", "presentation"],
        "personal": ["gym", "shopping", "doctor", "family", "hobby"],
        "finance": ["payment", "bill", "invoice", "tax", "budget", "expense"],
        "health": ["gym", "doctor", "medicine", "exercise", "diet", "sleep"],
        "learning": ["course", "study", "read", "practice", "tutorial", "learn"]
    }

    @staticmethod
    def suggest_priority(description: str, existing_tasks: List) -> str:
        """Suggest task priority based on description and context."""
        desc_lower = description.lower()

        # Check for urgent keywords
        for keyword in AIService.PRIORITY_KEYWORDS["high"]:
            if keyword in desc_lower:
                return "High"

        # Check for low priority keywords
        for keyword in AIService.PRIORITY_KEYWORDS["low"]:
            if keyword in desc_lower:
                return "Low"

        # Analyze existing tasks pattern
        if existing_tasks:
            high_count = sum(1 for t in existing_tasks if t.priority.value == "High")
            total = len(existing_tasks)

            # If too many high priority, suggest medium
            if high_count / total > 0.5:
                return "Medium"

        return "Medium"

    @staticmethod
    def suggest_category(description: str) -> str:
        """Suggest task category based on description."""
        desc_lower = description.lower()

        scores = {}
        for category, keywords in AIService.CATEGORY_SUGGESTIONS.items():
            score = sum(1 for keyword in keywords if keyword in desc_lower)
            if score > 0:
                scores[category] = score

        if scores:
            return max(scores, key=scores.get).capitalize()

        return "General"

    @staticmethod
    def suggest_due_date(description: str, category: str) -> datetime:
        """Suggest due date based on task type."""
        desc_lower = description.lower()

        # Urgent tasks - today or tomorrow
        if any(word in desc_lower for word in ["urgent", "asap", "critical"]):
            return datetime.now() + timedelta(days=1)

        # Payment/bill - end of month
        if any(word in desc_lower for word in ["payment", "bill", "invoice"]):
            today = datetime.now()
            if today.day < 25:
                return datetime(today.year, today.month, 28)
            else:
                next_month = today.month + 1 if today.month < 12 else 1
                next_year = today.year if today.month < 12 else today.year + 1
                return datetime(next_year, next_month, 5)

        # Default based on category
        category_defaults = {
            "work": 3,
            "personal": 7,
            "finance": 5,
            "health": 2,
            "learning": 14
        }

        days = category_defaults.get(category.lower(), 7)
        return datetime.now() + timedelta(days=days)

    @staticmethod
    def suggest_similar_tasks(description: str, existing_tasks: List) -> List[Dict]:
        """Find similar tasks for reference."""
        desc_lower = description.lower()
        desc_words = set(desc_lower.split())

        similar = []
        for task in existing_tasks:
            task_words = set(task.description.lower().split())
            overlap = len(desc_words & task_words)

            if overlap >= 2:
                similar.append({
                    "task": task,
                    "similarity": overlap,
                    "is_completed": task.is_completed
                })

        # Sort by similarity
        similar.sort(key=lambda x: x["similarity"], reverse=True)
        return similar[:3]

    @staticmethod
    def predict_completion_time(description: str, existing_tasks: List) -> int:
        """Predict task completion time in minutes."""
        desc_lower = description.lower()

        # Quick tasks
        if any(word in desc_lower for word in ["call", "email", "message", "quick"]):
            return 15

        # Medium tasks
        if any(word in desc_lower for word in ["meeting", "review", "check"]):
            return 30

        # Long tasks
        if any(word in desc_lower for word in ["develop", "write", "create", "design"]):
            return 120

        # Learn from similar completed tasks
        similar = AIService.suggest_similar_tasks(description, existing_tasks)
        completed_similar = [s for s in similar if s["is_completed"]]

        if completed_similar:
            avg_time = sum(s["task"].time_spent for s in completed_similar) / len(completed_similar)
            return int(avg_time / 60) if avg_time > 0 else 60

        return 60  # Default 1 hour

    @staticmethod
    def get_smart_suggestions(existing_tasks: List) -> List[str]:
        """Get smart task suggestions based on patterns."""
        suggestions = []

        # Analyze completion patterns
        if existing_tasks:
            categories = Counter(t.category for t in existing_tasks)
            most_common = categories.most_common(1)[0][0]

            # Suggest recurring maintenance tasks
            suggestions.append(f"Review {most_common} tasks progress")

        # Time-based suggestions
        now = datetime.now()
        if now.weekday() == 0:  # Monday
            suggestions.append("Plan weekly goals and priorities")
        elif now.weekday() == 4:  # Friday
            suggestions.append("Review completed tasks this week")

        if now.day == 1:  # First day of month
            suggestions.append("Review monthly goals and achievements")

        # Random productivity tips
        tips = [
            "Break down large tasks into smaller steps",
            "Set a timer and focus for 25 minutes (Pomodoro)",
            "Review and update task priorities",
            "Clear completed tasks to reduce clutter",
            "Schedule time blocks for deep work"
        ]
        suggestions.append(random.choice(tips))

        return suggestions[:3]

    @staticmethod
    def detect_dependencies(description: str, existing_tasks: List) -> List[int]:
        """Auto-detect potential task dependencies."""
        desc_lower = description.lower()
        dependencies = []

        # Keywords that indicate dependency
        dep_keywords = ["after", "when", "once", "requires", "depends", "needs"]

        if any(keyword in desc_lower for keyword in dep_keywords):
            # Try to find referenced tasks
            for task in existing_tasks:
                task_words = task.description.lower().split()
                desc_words = desc_lower.split()

                # Check for word overlap
                if len(set(task_words) & set(desc_words)) >= 2:
                    dependencies.append(task.id)

        return dependencies

    @staticmethod
    def analyze_productivity(tasks: List) -> Dict:
        """Analyze productivity patterns and provide insights."""
        if not tasks:
            return {"score": 0, "insights": ["Add more tasks to get insights"]}

        completed = [t for t in tasks if t.is_completed]
        pending = [t for t in tasks if not t.is_completed]

        completion_rate = len(completed) / len(tasks) * 100 if tasks else 0

        insights = []

        # Completion rate analysis
        if completion_rate > 80:
            insights.append("🎉 Excellent! You're crushing your tasks!")
        elif completion_rate > 50:
            insights.append("👍 Good progress! Keep the momentum going!")
        else:
            insights.append("⚡ Focus on completing pending tasks")

        # Overdue analysis
        overdue = [t for t in pending if t.due_date and t.due_date < datetime.now()]
        if overdue:
            insights.append(f"⚠️ {len(overdue)} tasks are overdue - prioritize them!")

        # High priority analysis
        high_priority_pending = [t for t in pending if t.priority.value == "High"]
        if len(high_priority_pending) > 5:
            insights.append(f"🔥 {len(high_priority_pending)} high priority tasks pending")

        # Category distribution
        categories = Counter(t.category for t in tasks)
        if len(categories) > 1:
            top_cat = categories.most_common(1)[0][0]
            insights.append(f"📊 Most active in {top_cat} category")

        return {
            "score": int(completion_rate),
            "insights": insights[:4],
            "completion_rate": completion_rate,
            "overdue_count": len(overdue),
            "pending_count": len(pending)
        }
