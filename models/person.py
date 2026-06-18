from __future__ import annotations

class Person:
    def __init__(self, name: str, email: str) -> None:
        self.name = name.strip()
        self.email = email.strip()

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"
