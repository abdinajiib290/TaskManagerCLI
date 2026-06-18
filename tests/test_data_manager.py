import json
from pathlib import Path
from storage.data_manager import DataManager


def test_data_manager_add_and_load(tmp_path: Path) -> None:
    path = tmp_path / "projects.json"
    manager = DataManager(path)

    user = manager.add_user("Alice", "alice@example.com")
    project = manager.add_project(user.id, "Website", "Landing page redesign", "2026-07-01")
    task = manager.add_task(project.id, "Design comps", "Create wireframes", "2026-06-25", [user.id])

    assert user.id == 1
    assert project.owner_id == user.id
    assert task.project_id == project.id
    assert manager.get_user(user.id).name == "Alice"
    assert manager.get_project(project.id).title == "Website"
    assert manager.get_task(task.id).title == "Design comps"

    reloaded = DataManager(path)
    assert len(reloaded.users) == 1
    assert len(reloaded.projects) == 1
    assert len(reloaded.tasks) == 1
    assert reloaded.get_user(1).email == "alice@example.com"
