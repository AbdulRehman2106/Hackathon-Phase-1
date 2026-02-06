# Data Model: Core Todo CLI Application

## Entities

### Task
Represents a single todo item in the system.

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| `id` | `int` | Unique identifier | Auto-incrementing, immutable |
| `description` | `str` | Task details | Cannot be empty or whitespace |
| `is_completed` | `bool` | Completion status | Defaults to `False` |

## State Transitions

- **Created**: `is_completed = False`
- **Completed**: `is_completed = True` (via toggle)
- **Reopened**: `is_completed = False` (via toggle)
- **Deleted**: Task removed from memory list
