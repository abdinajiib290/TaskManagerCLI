from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from models.user import User
from models.project import Project
from models.task import Task

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "projects.json"

class DataManager:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or DATA_FILE
        self.users: list[User] = []
        self.projects: list[Project] = []
        self.tasks: list[Task] = []
        self.load()

    def load(self) -> None:
        if not self.path.exists():
            self._initialize_file()
            return

        try:
            payload = json.loads(self.path.read_text())
            self.users = [User.from_dict(data) for data in payload.get("users", [])]
            self.projects = [Project.from_dict(data) for data in payload.get("projects", [])]
            self.tasks = [Task.from_dict(data) for data in payload.get("tasks", [])]
        except (json.JSONDecodeError, OSError):
            self._initialize_file()

    def save(self) -> None:
        payload = {
            "users": [user.to_dict() for user in self.users],
            "projects": [project.to_dict() for project in self.projects],
            "tasks": [task.to_dict() for task in self.tasks],
        }
        self.path.write_text(json.dumps(payload, indent=2))

    def _initialize_file(self) -> None:
        self.users = []
        self.projects = []
        self.tasks = []
        self.save()

    def _next_id(self, items: list[Any]) -> int:
        return max((item.id for item in items), default=0) + 1

    def add_user(self, name: str, email: str) -> User:
        user = User(self._next_id(self.users), name, email)
        self.users.append(user)
        self.save()
        return user

    def get_user(self, user_id: int) -> User | None:
        return next((u for u in self.users if u.id == user_id), None)

    def list_users(self) -> list[User]:
        return self.users

    def add_project(self, owner_id: int, title: str, description: str = "", due_date: str | None = None) -> Project:
        project = Project(self._next_id(self.projects), title, owner_id, description, due_date)
        self.projects.append(project)
        owner = self.get_user(owner_id)
        if owner:
            owner.assign_project(project.id)
        self.save()
        return project

    def get_project(self, project_id: int) -> Project | None:
        return next((p for p in self.projects if p.id == project_id), None)

    def list_projects(self) -> list[Project]:
        return self.projects

    def list_projects_for_user(self, user_id: int) -> list[Project]:
        return [p for p in self.projects if p.owner_id == user_id or user_id in p.contributor_ids]

    def add_task(self, project_id: int, title: str, description: str = "", due_date: str | None = None, assignee_ids: list[int] | None = None) -> Task:
        task = Task(self._next_id(self.tasks), title, project_id, description, assignee_ids, due_date)
        self.tasks.append(task)
        project = self.get_project(project_id)
        if project:
            project.add_task(task.id)
            for user_id in assignee_ids or []:
                project.add_contributor(user_id)
        self.save()
        return task

    def get_task(self, task_id: int) -> Task | None:
        return next((t for t in self.tasks if t.id == task_id), None)

    def complete_task(self, task_id: int) -> Task | None:
        task = self.get_task(task_id)
        if task:
            task.mark_complete()
            self.save()
        return task

    def list_tasks(self, project_id: int | None = None) -> list[Task]:
        if project_id is None:
            return self.tasks
        return [t for t in self.tasks if t.project_id == project_id]
