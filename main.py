from __future__ import annotations
import argparse
from pathlib import Path
from rich.console import Console
from rich.table import Table
from storage.data_manager import DataManager

console = Console()


def print_table(title: str, rows: list[tuple[str, ...]], columns: list[str]) -> None:
    table = Table(title=title)
    for column in columns:
        table.add_column(column)
    for row in rows:
        table.add_row(*row)
    console.print(table)


def main() -> None:
    parser = argparse.ArgumentParser(description="TaskManagerCLI: manage users, projects, and tasks")
    subparsers = parser.add_subparsers(dest="command")

    add_user = subparsers.add_parser("add-user", help="Create a new user")
    add_user.add_argument("name", type=str, help="User name")
    add_user.add_argument("email", type=str, help="User email")

    list_users = subparsers.add_parser("list-users", help="List all users")

    add_project = subparsers.add_parser("add-project", help="Create a new project")
    add_project.add_argument("owner_id", type=int, help="Owner user ID")
    add_project.add_argument("title", type=str, help="Project title")
    add_project.add_argument("description", type=str, nargs="?", default="", help="Project description")
    add_project.add_argument("due_date", type=str, nargs="?", default=None, help="Project due date")

    list_projects = subparsers.add_parser("list-projects", help="List all projects")

    user_projects = subparsers.add_parser("user-projects", help="List projects for a user")
    user_projects.add_argument("user_id", type=int, help="User ID for project filtering")

    add_task = subparsers.add_parser("add-task", help="Create a task for a project")
    add_task.add_argument("project_id", type=int, help="Project ID")
    add_task.add_argument("title", type=str, help="Task title")
    add_task.add_argument("description", type=str, nargs="?", default="", help="Task description")
    add_task.add_argument("due_date", type=str, nargs="?", default=None, help="Task due date")
    add_task.add_argument("assignees", nargs="*", type=int, help="Assignee user IDs")

    list_tasks = subparsers.add_parser("list-tasks", help="List all tasks or project-specific tasks")
    list_tasks.add_argument("project_id", type=int, nargs="?", help="Optional project ID to filter tasks")

    complete_task = subparsers.add_parser("complete-task", help="Mark a task complete")
    complete_task.add_argument("task_id", type=int, help="Task ID")

    parser.add_argument("--data", type=Path, default=Path("data/projects.json"), help="Path to JSON data file")

    args = parser.parse_args()
    manager = DataManager(args.data)

    if args.command == "add-user":
        user = manager.add_user(args.name, args.email)
        console.print(f"[green]User created:[/] {user}")
    elif args.command == "list-users":
        rows = [(str(user.id), user.name, user.email, str(len(user.project_ids))) for user in manager.list_users()]
        print_table("Users", rows, ["ID", "Name", "Email", "Projects"])
    elif args.command == "add-project":
        if not manager.get_user(args.owner_id):
            console.print(f"[red]No user found with ID {args.owner_id}.[/]")
            return
        project = manager.add_project(args.owner_id, args.title, args.description, args.due_date)
        console.print(f"[green]Project created:[/] {project.title} (ID {project.id})")
    elif args.command == "list-projects":
        rows = [(str(project.id), project.title, str(project.owner_id), project.due_date_summary(), str(len(project.task_ids))) for project in manager.list_projects()]
        print_table("Projects", rows, ["ID", "Title", "Owner ID", "Due Date", "Tasks"])
    elif args.command == "user-projects":
        user = manager.get_user(args.user_id)
        if not user:
            console.print(f"[red]No user found with ID {args.user_id}.[/]")
            return
        projects = manager.list_projects_for_user(args.user_id)
        rows = [(str(project.id), project.title, project.due_date_summary(), str(len(project.task_ids))) for project in projects]
        print_table(f"Projects for {user.name}", rows, ["ID", "Title", "Due Date", "Tasks"])
    elif args.command == "add-task":
        project = manager.get_project(args.project_id)
        if not project:
            console.print(f"[red]No project found with ID {args.project_id}.[/]")
            return
        task = manager.add_task(args.project_id, args.title, args.description, args.due_date, args.assignees)
        console.print(f"[green]Task created:[/] {task.title} (ID {task.id})")
    elif args.command == "list-tasks":
        tasks = manager.list_tasks(args.project_id)
        rows = [
            (
                str(task.id),
                task.title,
                str(task.project_id),
                task.status,
                task.due_date_readable,
                ", ".join(str(uid) for uid in task.assignee_ids) or "Unassigned",
            )
            for task in tasks
        ]
        print_table("Tasks", rows, ["ID", "Title", "Project ID", "Status", "Due Date", "Assignees"])
    elif args.command == "complete-task":
        task = manager.complete_task(args.task_id)
        if not task:
            console.print(f"[red]No task found with ID {args.task_id}.[/]")
            return
        console.print(f"[green]Task marked complete:[/] {task.title} (ID {task.id})")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
