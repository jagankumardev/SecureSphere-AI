"""SQLite persistence layer for DevTrack."""
from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_DB = Path(__file__).with_name("devtrack.db")

def connect(db_path: str | Path = DEFAULT_DB) -> sqlite3.Connection:
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database(db_path: str | Path = DEFAULT_DB) -> None:
    with connect(db_path) as connection:
        connection.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            assignee TEXT NOT NULL DEFAULT '',
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'To Do',
            due_date TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS bugs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            severity TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE CASCADE
        );
        """)

def create_project(name: str, description: str = "", db_path: str | Path = DEFAULT_DB) -> int:
    name = name.strip()
    if not name:
        raise ValueError("Project name is required.")
    with connect(db_path) as connection:
        cursor = connection.execute("INSERT INTO projects (name, description) VALUES (?, ?)", (name, description.strip()))
        return int(cursor.lastrowid)

def list_projects(db_path: str | Path = DEFAULT_DB) -> list[dict[str, Any]]:
    with connect(db_path) as connection:
        rows = connection.execute("SELECT * FROM projects ORDER BY name").fetchall()
    return [dict(row) for row in rows]

def create_task(project_id: int, title: str, description: str = "", assignee: str = "",
                priority: str = "Medium", status: str = "To Do", due_date: str = "",
                db_path: str | Path = DEFAULT_DB) -> int:
    title = title.strip()
    if not title:
        raise ValueError("Task title is required.")
    if priority not in {"Low", "Medium", "High", "Critical"}:
        raise ValueError("Invalid task priority.")
    if status not in {"To Do", "In Progress", "Blocked", "Done"}:
        raise ValueError("Invalid task status.")
    with connect(db_path) as connection:
        cursor = connection.execute(
            """INSERT INTO tasks (project_id, title, description, assignee, priority, status, due_date)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (project_id, title, description.strip(), assignee.strip(), priority, status, due_date))
        return int(cursor.lastrowid)

def update_task_status(task_id: int, status: str, db_path: str | Path = DEFAULT_DB) -> None:
    if status not in {"To Do", "In Progress", "Blocked", "Done"}:
        raise ValueError("Invalid task status.")
    with connect(db_path) as connection:
        cursor = connection.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
        if cursor.rowcount == 0:
            raise ValueError("Task not found.")

def list_tasks(project_id: int | None = None, db_path: str | Path = DEFAULT_DB) -> list[dict[str, Any]]:
    query = "SELECT tasks.*, projects.name AS project_name FROM tasks JOIN projects ON projects.id = tasks.project_id"
    params: tuple[Any, ...] = ()
    if project_id is not None:
        query += " WHERE project_id = ?"
        params = (project_id,)
    query += " ORDER BY tasks.created_at DESC, tasks.id DESC"
    with connect(db_path) as connection:
        rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]

def create_bug(project_id: int, title: str, description: str = "", severity: str = "Medium",
               status: str = "Open", db_path: str | Path = DEFAULT_DB) -> int:
    title = title.strip()
    if not title:
        raise ValueError("Bug title is required.")
    if severity not in {"Low", "Medium", "High", "Critical"}:
        raise ValueError("Invalid bug severity.")
    if status not in {"Open", "In Progress", "Resolved", "Closed"}:
        raise ValueError("Invalid bug status.")
    with connect(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO bugs (project_id, title, description, severity, status) VALUES (?, ?, ?, ?, ?)",
            (project_id, title, description.strip(), severity, status))
        return int(cursor.lastrowid)

def list_bugs(project_id: int | None = None, db_path: str | Path = DEFAULT_DB) -> list[dict[str, Any]]:
    query = "SELECT bugs.*, projects.name AS project_name FROM bugs JOIN projects ON projects.id = bugs.project_id"
    params: tuple[Any, ...] = ()
    if project_id is not None:
        query += " WHERE project_id = ?"
        params = (project_id,)
    query += " ORDER BY bugs.created_at DESC, bugs.id DESC"
    with connect(db_path) as connection:
        rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]
