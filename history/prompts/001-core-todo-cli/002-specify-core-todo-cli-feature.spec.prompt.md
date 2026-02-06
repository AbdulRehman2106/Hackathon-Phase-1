---
id: 2
title: Specify Core Todo CLI Feature
stage: spec
date: 2025-12-31
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-core-todo-cli
branch: 001-core-todo-cli
user: default
command: /sp.specify
labels: [spec, core-features]
links:
  spec: specs/001-core-todo-cli/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-core-todo-cli/spec.md
  - specs/001-core-todo-cli/checklists/requirements.md
tests:
  - none
---

## Prompt

Target audience: Students and beginner developers learning CLI-based Python apps
Focus: Build a fully functional in-memory Todo CLI app using spec-driven AI development

Success criteria:
- Implements all 5 core features
- Tasks have unique IDs and status indicators
- Proper error handling for invalid inputs
- Python code follows clean structure (`src/` folder)
- Ready to be extended in future phases (cloud-native, distributed)

Constraints:
- Python 3.13+
- CLI only
- Tasks stored in-memory
- Use Claude Code and Spec-Kit Plus for code generation

Not building:
- Persistent storage (no database)
- GUI or web interface
- Multi-user features

## Response snapshot

Created the feature branch `001-core-todo-cli` and generated the detailed feature specification. The spec covers task management (Add, View, Delete, Toggle) and robust interaction requirements tailored for student developers. A quality checklist was also generated and verified, confirming the specification is technology-agnostic and measurable.

## Outcome

- ✅ Impact: Defined the core functionality and success criteria for the in-memory Todo CLI application.
- 🧪 Tests: n/a
- 📁 Files: specs/001-core-todo-cli/spec.md, checklists/requirements.md
- 🔁 Next prompts: /sp.plan to design the technical architecture.
- 🧠 Reflection: Focusing on User Stories helped bridge the gap between "beginners" and "technical requirements".

## Evaluation notes (flywheel)

- Failure modes observed: PowerShell script parameter binding error (encountered and bypassed via manual commands).
- Graders run and results (PASS/FAIL): n/a
- Prompt variant (if applicable): n/a
- Next experiment (smallest change to try): Update PS script to handle spaces in feature descriptions more robustly or use a different quoting strategy.
