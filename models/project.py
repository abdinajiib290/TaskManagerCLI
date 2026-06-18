from __future__ import annotations
from datetime import datetime
from typing import Optional

class Project:
    def __init__(
        self,
        project_id: int,
        title: str,
        owner_id: int,
        description: str = "",
        due_date: Optional[str] = None,
        contributor_ids: list[int] | None = None,
    ) -> None:
        self.id = project_id
        self.title = title.strip()
        self.description = description.strip()
        self.owner_id = owner_id
        self.contributor_ids = contributor_ids or []
        self.task_ids: list[int] = []
        self.due_date = due_date

    @property
    def status(self) -> str:
        return "Active" if self.task_ids else "No tasks"

    def add_task(self, task_id: int) -> None:
        if task_id not in self.task_ids:
            self.task_ids.append(task_id)

    def add_contributor(self, user_id: int) -> None:
        if user_id not in self.contributor_ids:
            self.contributor_ids.append(user_id)

    def due_date_summary(self) -> str:
        return self.due_date or "No due date"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "owner_id": self.owner_id,
            "contributor_ids": self.contributor_ids,
            "task_ids": self.task_ids,
            "due_date": self.due_date,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Project:
        project = cls(
            data["id"],
            data["title"],
            data["owner_id"],
            data.get("description", ""),
            data.get("due_date"),
            data.get("contributor_ids", []),
        )
        project.task_ids = data.get("task_ids", [])
        return project

    def __str__(self) -> str:
        contributor_label = ", ".join(str(uid) for uid in self.contributor_ids) or "None"
        return (
            f"Project {self.id}: {self.title}\n"
            f"  Owner ID: {self.owner_id}\n"
            f"  Description: {self.description}\n"
            f"  Due Date: {self.due_date_summary()}\n"
            f"  Contributors: {contributor_label}\n"
            f"  Tasks: {len(self.task_ids)}"
        )
