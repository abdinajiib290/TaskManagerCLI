from __future__ import annotations
from datetime import datetime
from typing import Optional
from dateutil.parser import parse as parse_datetime

class Task:
    def __init__(
        self,
        task_id: int,
        title: str,
        project_id: int,
        description: str = "",
        assignee_ids: list[int] | None = None,
        due_date: Optional[str] = None,
        completed: bool = False,
    ) -> None:
        self.id = task_id
        self.title = title.strip()
        self.description = description.strip()
        self.project_id = project_id
        self.assignee_ids = assignee_ids or []
        self.due_date = due_date
        self.completed = completed
        self.created_at = datetime.now().isoformat()

    @property
    def status(self) -> str:
        return "Complete" if self.completed else "In Progress"

    @property
    def due_date_readable(self) -> str:
        if not self.due_date:
            return "No due date"
        try:
            parsed = parse_datetime(self.due_date)
            return parsed.strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            return self.due_date

    def mark_complete(self) -> None:
        self.completed = True

    def assign_user(self, user_id: int) -> None:
        if user_id not in self.assignee_ids:
            self.assignee_ids.append(user_id)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "project_id": self.project_id,
            "description": self.description,
            "assignee_ids": self.assignee_ids,
            "due_date": self.due_date,
            "completed": self.completed,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Task:
        task = cls(
            data["id"],
            data["title"],
            data["project_id"],
            data.get("description", ""),
            data.get("assignee_ids", []),
            data.get("due_date"),
            data.get("completed", False),
        )
        task.created_at = data.get("created_at", task.created_at)
        return task

    def __str__(self) -> str:
        assignees = ", ".join(str(uid) for uid in self.assignee_ids) or "Unassigned"
        return (
            f"Task {self.id}: {self.title}\n"
            f"  Project ID: {self.project_id}\n"
            f"  Status: {self.status}\n"
            f"  Assignees: {assignees}\n"
            f"  Due Date: {self.due_date_readable}"
        )
