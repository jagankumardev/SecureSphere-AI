# DevTrack — Software Development Tracker

DevTrack is a lightweight project-management and issue-tracking application for software development teams. Plan work, track tasks, record bugs, and review project health from one dashboard.

## Features
- Create and manage software projects.
- Add tasks with assignee, priority, status, and due date.
- Record bugs with severity, status, and reproduction notes.
- Filter tasks by status.
- Dashboard metrics and Plotly charts.
- Export task and bug records to CSV.
- Persistent local storage using SQLite.
- Input validation and automated unit tests.

## Actual technology stack
- **Python 3.10+** — application logic.
- **Streamlit** — web interface.
- **SQLite** (Python standard library `sqlite3`) — persistent database.
- **Pandas** — tables and CSV export.
- **Plotly** — dashboard charts.
- **Pytest** — automated tests.

This project reuses the real Python/Streamlit/Pandas/Plotly/Pytest stack present in SecureSphere AI. It does not claim to use Flask, Django, HTML/CSS frameworks, or machine-learning libraries because they are not used here.

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app creates `devtrack.db` automatically on first run.

## Run tests
```bash
pip install -r requirements-dev.txt
pytest -q
```

## Structure
```
Software-Development-Tracker/
├── app.py
├── database.py
├── requirements.txt
├── requirements-dev.txt
├── README.md
└── tests/
    └── test_database.py
```

## Scope
This is a local single-user starter application. Authentication, cloud hosting, real-time collaboration, and external integrations are not included. Do not store sensitive production data without adding appropriate security controls.
