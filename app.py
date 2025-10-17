import streamlit as st
import json
import os
from datetime import datetime

# File to store tasks locally
TASK_FILE = "tasks.json"

# ----------------- Helper Functions -----------------
def load_tasks():
    """Load tasks from local JSON file."""
    if os.path.exists(TASK_FILE):
        with open(TASK_FILE, "r") as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    """Save tasks to local JSON file."""
    with open(TASK_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

def add_task(title, description, due_date, due_time, priority):
    """Add a new task."""
    tasks = load_tasks()
    task = {
        "id": len(tasks) + 1,
        "title": title,
        "description": description,
        "due_date": str(due_date),
        "due_time": str(due_time),
        "priority": priority
    }
    tasks.append(task)
    save_tasks(tasks)

def delete_task(task_id):
    """Delete a task by ID and reassign IDs."""
    tasks = load_tasks()
    tasks = [t for t in tasks if t["id"] != task_id]
    for i, t in enumerate(tasks, start=1):
        t["id"] = i
    save_tasks(tasks)

# ----------------- Streamlit App -----------------
st.set_page_config(page_title="Offline Task Prioritizer", layout="wide")
st.title("🧠 Task Prioritizer")

# ----------------- Session State for Rerun -----------------
if "rerun" not in st.session_state:
    st.session_state["rerun"] = False

if st.session_state["rerun"]:
    st.session_state["rerun"] = False
    st.experimental_set_query_params()  # forces rerun

# ----------------- Sidebar: Add Task -----------------
st.sidebar.header("➕ Add a New Task")
with st.sidebar.form("add_task_form"):
    title = st.text_input("Task Title")
    description = st.text_area("Description")
    due_date = st.date_input("Due Date")
    due_time = st.time_input("Due Time", value=datetime.now().time())
    priority = st.selectbox("Priority", ["Low", "Medium", "High"])
    submitted = st.form_submit_button("Add Task")

    if submitted:
        if title.strip() == "":
            st.sidebar.error("Task title cannot be empty!")
        else:
            add_task(title, description, due_date, due_time, priority)
            st.sidebar.success(f"Task '{title}' added successfully!")

# ----------------- Main: View Tasks -----------------
st.subheader("📋 All Tasks")
sort_by = st.selectbox("Sort Tasks By", ["due_date", "priority", "title"])
all_tasks = load_tasks()

# Sort tasks
if sort_by in ["due_date", "title", "priority"]:
    all_tasks.sort(key=lambda x: x.get(sort_by, ""))

if not all_tasks:
    st.info("No tasks added yet.")
else:
    for task in all_tasks:
        with st.expander(f"🗂️ {task['title']} — {task.get('priority', 'N/A')} Priority"):
            st.write(f"**Description:** {task.get('description', 'No description')}")
            st.write(f"**Due Date:** {task.get('due_date', '')}")
            st.write(f"**Due Time:** {task.get('due_time', '')}")
            st.write(f"**Priority:** {task.get('priority', '')}")
            
            delete = st.button(f"❌ Delete '{task['title']}'", key=task["id"])
            if delete:
                delete_task(task["id"])
                st.warning(f"Task '{task['title']}' deleted.")
                st.session_state["rerun"] = True
