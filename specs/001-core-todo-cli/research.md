# Research: Core Todo CLI Application

## Decision: Task ID Format
- **Selected**: **Auto-incrementing Integer**
- **Rationale**: Much more readable than UUIDs for humans, easier for beginners to type when deleting or toggling tasks (e.g., `delete 1` vs `delete 550e8400-e29b-41d4-a716-446655440000`).
- **Alternatives Considered**: UUID (better for distributed systems but adds unnecessary complexity here).

## Decision: In-Memory Storage Structure
- **Selected**: **List of Dicts** (with an emphasis on simplicity) or **Dataclasses**.
- **Rationale**: For beginners, `dict` is foundational. However, `dataclasses` (available in Python 3.13) provide a cleaner, more structured "object-like" approach that is very educational. We will use a `TodoManager` class that manages a list of `Task` objects.
- **Alternatives Considered**: Simple list of dicts (works, but harder to maintain field consistency).

## Decision: CLI Interaction Pattern
- **Selected**: **Menu-Driven (Loop)**
- **Rationale**: Command-driven (CLI args) is powerful but requires a higher conceptual load for beginners. A menu-driven interface provides immediate discoverability (the user sees what they can do as soon as they run the app).
- **Alternatives Considered**: Command-driven (argparse). We will implement a simple loop that reads user input.

## Decision: Error Handling Strategy
- **Selected**: **Graceful Feedback via Return Values & Messages**
- **Rationale**: Beginners often struggle with nested try-except blocks. We will use a mix of input validation before operations and simple "print and continue" error handling within the main loop.
- **Alternatives Considered**: Raising Custom Exceptions (good for advanced users, may be confusing for absolute beginners).
