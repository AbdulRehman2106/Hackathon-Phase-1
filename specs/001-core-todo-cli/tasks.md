# Tasks: Core Todo CLI Application

**Input**: Design documents from `/specs/001-core-todo-cli/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Manual CLI validation per user story.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure (`src/`, `specs_history/`)
- [x] T002 Initialize Python 3.13 project structure
- [x] T003 Configure linting (PEP 8)

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

- [x] T004 Implement `Task` dataclass in `src/task.py`
- [x] T005 Create `TodoManager` class skeleton with in-memory list in `src/todo_manager.py`

## Phase 3: User Story 1 - Task Management Fundamentals (Priority: P1) 🎯 MVP

**Goal**: Implement basic CRUD (Add, View, Delete) for tasks.

**Independent Test**: Add "Study Python", verify it appears in list with ID 1, then delete it and verify list is empty.

- [x] T006 [US1] Implement `add_task` method in `src/todo_manager.py`
- [x] T007 [US1] Implement `get_all_tasks` method in `src/todo_manager.py`
- [x] T008 [US1] Implement `delete_task` method in `src/todo_manager.py`
- [x] T009 [US1] Create main CLI loop with menu options for Add, View, Delete in `src/main.py`

## Phase 4: User Story 2 - Task Completion Tracking (Priority: P2)

**Goal**: Implement status toggling (Pending/Complete).

**Independent Test**: Add task, toggle it to complete, verify status shows Completed, toggle again to verify Pending.

- [x] T010 [US2] Implement `toggle_task` method in `src/todo_manager.py`
- [x] T011 [US2] Add Toggle option to CLI menu in `src/main.py`
- [x] T012 [US2] Update display logic to show completion status icons/text in `src/main.py`

## Phase 5: User Story 3 - Robust Interaction & Updates (Priority: P3)

**Goal**: Graceful error handling and task updates.

**Independent Test**: Attempt to delete non-existent ID; verify error message. Update existing task text and verify change.

- [x] T013 [US3] Implement `update_task` method in `src/todo_manager.py`
- [x] T014 [US3] Add Update option to CLI menu in `src/main.py`
- [x] T015 [US3] Implement input validation for IDs and descriptions in `src/main.py`
- [x] T016 [US3] Add try-except blocks for input conversion errors in `src/main.py`

## Phase 6: Polish & Documentation

**Purpose**: Final documentation and cleanup.

- [x] T017 [P] Write `README.md` with project overview and instructions
- [x] T018 [P] Write `CLAUDE.md` with development rules and commands
- [x] T019 Run final manual validation against `quickstart.md`

## Dependencies & Execution Order

1. **Setup (Phase 1)** -> **Foundational (Phase 2)**
2. **Foundational (Phase 2)** -> **User Story 1 (Phase 3)**
3. **User Story 1 (Phase 3)** -> **User Story 2 & 3 (Phase 4 & 5)**
4. **All User Stories** -> **Polish (Phase 6)**

### Parallel Opportunities
- T017 and T018 can be done in parallel.
- Once Foundational logic is done, CLI menu work (T009, T011, T014) can be done in parallel with logic implementation if interfaces are stable.
