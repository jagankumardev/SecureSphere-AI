"""DevTrack: a project and issue tracker for software teams."""
import pandas as pd
import plotly.express as px
import streamlit as st

from database import (create_bug, create_project, create_task, initialize_database,
                      list_bugs, list_projects, list_tasks, update_task_status)

st.set_page_config(page_title="DevTrack | Software Project Manager", page_icon="🧩", layout="wide")
initialize_database()
st.title("🧩 DevTrack")
st.caption("Plan software work, track delivery, and keep bugs visible.")

projects = list_projects()
with st.sidebar:
    st.header("Workspace")
    page = st.radio("Navigate", ["Overview", "Projects", "Tasks", "Bug Tracker"])
    st.divider()
    st.caption("DevTrack · Local SQLite workspace")

if page == "Projects":
    st.subheader("Projects")
    with st.form("new_project", clear_on_submit=True):
        name = st.text_input("Project name")
        description = st.text_area("Description")
        if st.form_submit_button("Create project"):
            try:
                create_project(name, description)
                st.success("Project created.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
    if projects:
        st.dataframe(pd.DataFrame(projects)[["id", "name", "description", "created_at"]], use_container_width=True, hide_index=True)
    else:
        st.info("Create your first project to get started.")

elif page == "Tasks":
    st.subheader("Task Board")
    if not projects:
        st.info("Create a project before adding tasks.")
    else:
        project_map = {p["name"]: p["id"] for p in projects}
        chosen = st.selectbox("Project", list(project_map))
        project_id = project_map[chosen]
        with st.expander("＋ Add a task", expanded=True):
            with st.form("new_task", clear_on_submit=True):
                title = st.text_input("Task title")
                description = st.text_area("Details")
                c1, c2, c3 = st.columns(3)
                assignee = c1.text_input("Assignee")
                priority = c2.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
                status = c3.selectbox("Status", ["To Do", "In Progress", "Blocked", "Done"])
                due_date = st.date_input("Due date").isoformat()
                if st.form_submit_button("Save task"):
                    try:
                        create_task(project_id, title, description, assignee, priority, status, due_date)
                        st.success("Task added.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))
        tasks = list_tasks(project_id)
        if tasks:
            task_df = pd.DataFrame(tasks)
            statuses = ["To Do", "In Progress", "Blocked", "Done"]
            status_filter = st.multiselect("Filter by status", statuses, default=statuses)
            filtered = task_df[task_df["status"].isin(status_filter)]
            st.dataframe(filtered[["id", "title", "assignee", "priority", "status", "due_date"]], use_container_width=True, hide_index=True)
            task_ids = {f'#{t["id"]} - {t["title"]}': t["id"] for t in tasks}
            selected_task = st.selectbox("Update task status", list(task_ids))
            new_status = st.selectbox("New status", statuses, key="update_status")
            if st.button("Update status"):
                update_task_status(task_ids[selected_task], new_status)
                st.success("Task status updated.")
                st.rerun()
            st.download_button("Download tasks CSV", filtered.to_csv(index=False).encode("utf-8"), "devtrack_tasks.csv", "text/csv")
        else:
            st.info("No tasks yet for this project.")

elif page == "Bug Tracker":
    st.subheader("Bug Tracker")
    if not projects:
        st.info("Create a project before logging bugs.")
    else:
        project_map = {p["name"]: p["id"] for p in projects}
        chosen = st.selectbox("Project", list(project_map))
        project_id = project_map[chosen]
        with st.form("new_bug", clear_on_submit=True):
            title = st.text_input("Bug title")
            description = st.text_area("Steps to reproduce / expected behaviour")
            severity = st.selectbox("Severity", ["Low", "Medium", "High", "Critical"])
            status = st.selectbox("Bug status", ["Open", "In Progress", "Resolved", "Closed"])
            if st.form_submit_button("Report bug"):
                try:
                    create_bug(project_id, title, description, severity, status)
                    st.success("Bug recorded.")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
        bugs = list_bugs(project_id)
        if bugs:
            bug_df = pd.DataFrame(bugs)
            st.dataframe(bug_df[["id", "title", "severity", "status", "description", "created_at"]], use_container_width=True, hide_index=True)
            st.download_button("Download bugs CSV", bug_df.to_csv(index=False).encode("utf-8"), "devtrack_bugs.csv", "text/csv")
        else:
            st.info("No bugs have been reported for this project.")

else:
    tasks = list_tasks()
    bugs = list_bugs()
    done_tasks = sum(task["status"] == "Done" for task in tasks)
    open_bugs = sum(bug["status"] in {"Open", "In Progress"} for bug in bugs)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Projects", len(projects))
    c2.metric("Total tasks", len(tasks))
    c3.metric("Completed tasks", done_tasks)
    c4.metric("Open bugs", open_bugs)
    left, right = st.columns(2)
    if tasks:
        task_df = pd.DataFrame(tasks)
        with left:
            st.subheader("Tasks by status")
            counts = task_df["status"].value_counts().rename_axis("Status").reset_index(name="Tasks")
            st.plotly_chart(px.bar(counts, x="Status", y="Tasks", color="Status"), use_container_width=True)
        with right:
            st.subheader("Tasks by project")
            project_counts = task_df.groupby("project_name").size().reset_index(name="Tasks")
            st.plotly_chart(px.pie(project_counts, names="project_name", values="Tasks", hole=0.45), use_container_width=True)
    else:
        st.info("Your dashboard will show task analytics after you add work items.")
    if bugs:
        st.subheader("Bug severity overview")
        bug_df = pd.DataFrame(bugs)
        severity_counts = bug_df["severity"].value_counts().rename_axis("Severity").reset_index(name="Bugs")
        st.plotly_chart(px.bar(severity_counts, x="Severity", y="Bugs", color="Severity"), use_container_width=True)
