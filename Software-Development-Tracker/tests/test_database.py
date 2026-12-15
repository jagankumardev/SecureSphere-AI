import pytest
from database import (create_bug, create_project, create_task, initialize_database,
                      list_bugs, list_projects, list_tasks, update_task_status)

@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test_devtrack.db"
    initialize_database(path)
    return path

def test_create_and_list_project(db_path):
    project_id = create_project("Website Redesign", "Refresh the company website", db_path)
    projects = list_projects(db_path)
    assert len(projects) == 1
    assert projects[0]["id"] == project_id
    assert projects[0]["name"] == "Website Redesign"

def test_task_lifecycle(db_path):
    project_id = create_project("Mobile App", db_path=db_path)
    task_id = create_task(project_id, "Build login screen", priority="High", db_path=db_path)
    assert list_tasks(project_id, db_path)[0]["id"] == task_id
    update_task_status(task_id, "In Progress", db_path)
    assert list_tasks(project_id, db_path)[0]["status"] == "In Progress"

def test_bug_creation(db_path):
    project_id = create_project("API Service", db_path=db_path)
    bug_id = create_bug(project_id, "Unexpected 500 response", severity="Critical", db_path=db_path)
    bugs = list_bugs(project_id, db_path)
    assert bugs[0]["id"] == bug_id
    assert bugs[0]["severity"] == "Critical"
    assert bugs[0]["status"] == "Open"

def test_blank_project_name_is_rejected(db_path):
    with pytest.raises(ValueError, match="Project name is required"):
        create_project("   ", db_path=db_path)

def test_invalid_task_status_is_rejected(db_path):
    project_id = create_project("Test Project", db_path=db_path)
    with pytest.raises(ValueError, match="Invalid task status"):
        create_task(project_id, "Write tests", status="Started", db_path=db_path)
