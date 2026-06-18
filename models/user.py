from __future__ import annotations
from models.person import Person

class User(Person):
    def __init__(self, user_id: int, name: str, email: str) -> None:
        super().__init__(name, email)
        self.id = user_id
        self.project_ids: list[int] = []

    @property
    def display_name(self) -> str:
        return f"[{self.id}] {self.name}"

    def assign_project(self, project_id: int) -> None:
        if project_id not in self.project_ids:
            self.project_ids.append(project_id)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "project_ids": self.project_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> User:
        user = cls(data["id"], data["name"], data["email"])
        user.project_ids = data.get("project_ids", [])
        return user

    def __str__(self) -> str:
        return f"User {self.id}: {self.name} ({self.email})"
