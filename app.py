"""
Flask backend for the Student Task Manager web application.
Connects the HTML/CSS/JS frontend with the SQLite database module.
"""

import os
import re
from functools import wraps
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from database import database

app = Flask(__name__)
# Secret key for signing session cookies (uses env var if set, otherwise a dev default)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "student-task-manager-dev-secret-key")

# Ensure database tables exist on startup
database.init_db()

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def login_required_api(view_func):
    """Decorator for API routes that require an authenticated user."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Authentication required. Please log in."}), 401
        return view_func(*args, **kwargs)
    return wrapped


# ---------------------------------------------------------------------------
# Page Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login_page"))


@app.route("/login")
def login_page():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/register")
def register_page():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    return render_template("dashboard.html", user_name=session.get("user_name", "Student"))


# ---------------------------------------------------------------------------
# Authentication API Routes
# ---------------------------------------------------------------------------

@app.route("/api/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name or len(name) < 2:
        return jsonify({"error": "Name must be at least 2 characters long."}), 400
    if not email or not EMAIL_REGEX.match(email):
        return jsonify({"error": "Please enter a valid email address."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    hashed_password = generate_password_hash(password)
    user_id = database.add_user(name, email, hashed_password)
    if user_id is None:
        return jsonify({"error": "An account with this email already exists."}), 409

    return jsonify({"message": "Registration successful. You can now log in."}), 201


@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = database.get_user_by_email(email)
    if not user or not check_password_hash(user["password"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    return jsonify({"message": "Login successful.", "user": {"id": user["id"], "name": user["name"]}}), 200


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"message": "Logged out successfully."}), 200


# ---------------------------------------------------------------------------
# Task API Routes
# ---------------------------------------------------------------------------

@app.route("/api/tasks", methods=["GET"])
@login_required_api
def api_get_tasks():
    user_id = session["user_id"]
    status_filter = request.args.get("status")

    all_tasks = database.get_all_tasks(user_id)
    total_count = len(all_tasks)
    pending_count = sum(1 for t in all_tasks if t["status"] == "Pending")
    completed_count = sum(1 for t in all_tasks if t["status"] == "Completed")

    if status_filter in database.VALID_STATUSES:
        filtered_tasks = [t for t in all_tasks if t["status"] == status_filter]
    else:
        filtered_tasks = all_tasks

    return jsonify({
        "tasks": filtered_tasks,
        "counts": {
            "total": total_count,
            "pending": pending_count,
            "completed": completed_count,
        },
    }), 200


@app.route("/api/tasks", methods=["POST"])
@login_required_api
def api_add_task():
    user_id = session["user_id"]
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()

    if not title:
        return jsonify({"error": "Task title is required."}), 400

    task_id = database.add_task(user_id, title, description)
    if task_id is None:
        return jsonify({"error": "Failed to create task."}), 500

    task = database.get_task_by_id(task_id, user_id)
    return jsonify({"message": "Task created.", "task": task}), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
@login_required_api
def api_update_task(task_id):
    user_id = session["user_id"]
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    status = data.get("status")

    if not title:
        return jsonify({"error": "Task title is required."}), 400
    if status is not None and status not in database.VALID_STATUSES:
        return jsonify({"error": "Invalid status. Must be 'Pending' or 'Completed'."}), 400

    updated = database.update_task(task_id, user_id, title, description, status)
    if not updated:
        return jsonify({"error": "Task not found or access denied."}), 404

    task = database.get_task_by_id(task_id, user_id)
    return jsonify({"message": "Task updated.", "task": task}), 200


@app.route("/api/tasks/<int:task_id>/status", methods=["PATCH"])
@login_required_api
def api_update_task_status(task_id):
    user_id = session["user_id"]
    data = request.get_json(silent=True) or {}
    status = data.get("status")

    if status not in database.VALID_STATUSES:
        return jsonify({"error": "Status must be 'Pending' or 'Completed'."}), 400

    updated = database.update_task_status(task_id, user_id, status)
    if not updated:
        return jsonify({"error": "Task not found or access denied."}), 404

    task = database.get_task_by_id(task_id, user_id)
    return jsonify({"message": "Task status updated.", "task": task}), 200


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
@login_required_api
def api_delete_task(task_id):
    user_id = session["user_id"]
    deleted = database.delete_task(task_id, user_id)
    if not deleted:
        return jsonify({"error": "Task not found or access denied."}), 404

    return jsonify({"message": "Task deleted."}), 200


if __name__ == "__main__":
    app.run(debug=True)
