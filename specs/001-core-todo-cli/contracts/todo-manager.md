# Internal API Contracts: TodoManager

## Class: `TodoManager`

Responsible for core logic and in-memory list management.

### `add_task(description: str) -> Task`
- **Purpose**: Creates and adds a new task.
- **Input**: `description` (non-empty string).
- **Output**: Returns the newly created `Task` object.
- **Error**: Raises `ValueError` if description is empty.

### `get_all_tasks() -> List[Task]`
- **Purpose**: Retrieves all tasks.
- **Output**: Returns the current list of tasks.

### `delete_task(task_id: int) -> bool`
- **Purpose**: Removes a task by ID.
- **Input**: `task_id`.
- **Output**: `True` if successfully deleted, `False` if ID not found.

### `toggle_task(task_id: int) -> bool`
- **Purpose**: Switches `is_completed` status of a task.
- **Input**: `task_id`.
- **Output**: `True` if toggled, `False` if ID not found.

### `update_task(task_id: int, new_description: str) -> bool`
- **Purpose**: Updates the text of an existing task.
- **Input**: `task_id`, `new_description`.
- **Output**: `True` if updated, `False` if not found or invalid input.
