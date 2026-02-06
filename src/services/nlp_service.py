"""Natural Language Processing service for task parsing."""
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple
import re

try:
    import dateparser
    DATEPARSER_AVAILABLE = True
except ImportError:
    DATEPARSER_AVAILABLE = False


class NLPService:
    """Parse natural language task descriptions."""

    # Priority keywords
    PRIORITY_HIGH = ["urgent", "asap", "critical", "important", "emergency", "immediately"]
    PRIORITY_LOW = ["maybe", "sometime", "eventually", "consider", "whenever", "someday"]

    # Time keywords
    TIME_TODAY = ["today", "tonight", "this evening"]
    TIME_TOMORROW = ["tomorrow", "tmr"]
    TIME_THIS_WEEK = ["this week", "by friday", "end of week"]
    TIME_NEXT_WEEK = ["next week", "following week"]

    # Category keywords
    CATEGORY_KEYWORDS = {
        "work": ["meeting", "email", "project", "deadline", "presentation", "office", "client"],
        "personal": ["home", "family", "friend", "personal", "hobby"],
        "finance": ["pay", "bill", "invoice", "payment", "expense", "budget"],
        "health": ["doctor", "gym", "exercise", "medicine", "appointment", "workout"],
        "shopping": ["buy", "purchase", "shop", "store", "order"],
        "learning": ["learn", "study", "course", "tutorial", "practice", "read"]
    }

    @staticmethod
    def parse_natural_language(text: str) -> Dict:
        """Parse natural language task description into structured data."""
        text_lower = text.lower()

        result = {
            "description": text,
            "priority": "Medium",
            "category": "General",
            "due_date": None,
            "tags": []
        }

        # Extract and clean description
        cleaned_desc, extracted_info = NLPService._extract_metadata(text)
        result["description"] = cleaned_desc

        # Detect priority
        priority = NLPService._detect_priority(text_lower)
        if priority:
            result["priority"] = priority

        # Detect category
        category = NLPService._detect_category(text_lower)
        if category:
            result["category"] = category

        # Extract due date
        due_date = NLPService._extract_due_date(text_lower)
        if due_date:
            result["due_date"] = due_date

        # Extract tags
        tags = NLPService._extract_tags(text)
        if tags:
            result["tags"] = tags

        return result

    @staticmethod
    def _extract_metadata(text: str) -> Tuple[str, Dict]:
        """Extract metadata from text and return cleaned description."""
        extracted = {}

        # Remove priority markers
        text = re.sub(r'\[urgent\]|\[important\]|\[!+\]', '', text, flags=re.IGNORECASE)

        # Remove due date expressions for cleaner description
        text = re.sub(r'(by|due|on|before)\s+\w+(\s+\d+)?', '', text, flags=re.IGNORECASE)

        # Remove category markers
        text = re.sub(r'#\w+', '', text)

        # Clean up extra spaces
        text = ' '.join(text.split())

        return text.strip(), extracted

    @staticmethod
    def _detect_priority(text: str) -> Optional[str]:
        """Detect task priority from text."""
        if any(keyword in text for keyword in NLPService.PRIORITY_HIGH):
            return "High"
        elif any(keyword in text for keyword in NLPService.PRIORITY_LOW):
            return "Low"
        return None

    @staticmethod
    def _detect_category(text: str) -> Optional[str]:
        """Detect task category from text."""
        scores = {}

        for category, keywords in NLPService.CATEGORY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                scores[category] = score

        if scores:
            return max(scores, key=scores.get).capitalize()

        return None

    @staticmethod
    def _extract_due_date(text: str) -> Optional[datetime]:
        """Extract due date from natural language."""
        now = datetime.now()

        # Today
        if any(word in text for word in NLPService.TIME_TODAY):
            return now.replace(hour=23, minute=59, second=59)

        # Tomorrow
        if any(word in text for word in NLPService.TIME_TOMORROW):
            return now + timedelta(days=1)

        # This week (Friday)
        if any(phrase in text for phrase in NLPService.TIME_THIS_WEEK):
            days_until_friday = (4 - now.weekday()) % 7
            if days_until_friday == 0:
                days_until_friday = 7
            return now + timedelta(days=days_until_friday)

        # Next week
        if any(phrase in text for phrase in NLPService.TIME_NEXT_WEEK):
            return now + timedelta(days=7)

        # Try dateparser if available
        if DATEPARSER_AVAILABLE:
            try:
                parsed_date = dateparser.parse(
                    text,
                    settings={'PREFER_DATES_FROM': 'future'}
                )
                if parsed_date and parsed_date > now:
                    return parsed_date
            except:
                pass

        # Look for specific date patterns
        date_patterns = [
            (r'(\d{1,2})/(\d{1,2})/(\d{4})', '%m/%d/%Y'),
            (r'(\d{4})-(\d{1,2})-(\d{1,2})', '%Y-%m-%d'),
            (r'(\d{1,2})-(\d{1,2})-(\d{4})', '%d-%m-%Y'),
        ]

        for pattern, format_str in date_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    return datetime.strptime(match.group(0), format_str)
                except:
                    pass

        return None

    @staticmethod
    def _extract_tags(text: str) -> list:
        """Extract hashtags from text."""
        tags = re.findall(r'#(\w+)', text)
        return [tag.lower() for tag in tags]

    @staticmethod
    def suggest_completions(partial: str, existing_tasks: list) -> list:
        """Suggest task completions based on partial input."""
        if len(partial) < 2:
            return []

        partial_lower = partial.lower()
        suggestions = []

        # Find similar task descriptions
        for task in existing_tasks:
            desc_lower = task.description.lower()
            if partial_lower in desc_lower:
                suggestions.append(task.description)

        # Remove duplicates and limit
        suggestions = list(set(suggestions))[:5]

        return suggestions

    @staticmethod
    def get_example_formats(self) -> list:
        """Return example natural language task formats."""
        return [
            "Buy groceries tomorrow #shopping",
            "Urgent: Fix bug in production",
            "Call doctor for appointment this week",
            "Pay electricity bill by Friday #finance",
            "Learn Python course next week #learning",
            "Meeting with client today at 3pm",
            "Maybe read that book sometime",
            "Exercise at gym tonight #health"
        ]
