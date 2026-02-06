"""Project management system."""
import json
import os
from typing import List, Optional
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from models.project import Project

class ProjectManager:
    """Manage projects."""

    def __init__(self, projects_file: str = "data/projects.json"):
        self.projects_file = projects_file
        self.projects: List[Project] = []
        self._load()

    def _save(self):
        """Save projects to JSON."""
        os.makedirs(os.path.dirname(self.projects_file), exist_ok=True)
        with open(self.projects_file, 'w') as f:
            json.dump([p.to_dict() for p in self.projects], f, indent=4)

    def _load(self):
        """Load projects from JSON."""
        if os.path.exists(self.projects_file):
            try:
                with open(self.projects_file, 'r') as f:
                    data = json.load(f)
                    self.projects = [Project.from_dict(p) for p in data]
            except:
                self.projects = []

    def create_project(self, name: str, description: str = "") -> Project:
        """Create a new project."""
        project_id = name.lower().replace(" ", "_")
        if self.get_project(project_id):
            raise ValueError(f"Project '{name}' already exists")

        project = Project(id=project_id, name=name, description=description)
        self.projects.append(project)
        self._save()
        return project

    def get_project(self, project_id: str) -> Optional[Project]:
        """Get project by ID."""
        return next((p for p in self.projects if p.id == project_id), None)

    def list_projects(self) -> List[Project]:
        """List all projects."""
        return self.projects

    def delete_project(self, project_id: str) -> bool:
        """Delete a project."""
        project = self.get_project(project_id)
        if project:
            self.projects.remove(project)
            self._save()
            return True
        return False
