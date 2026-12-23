"""
Database module for the Student Task Manager project.
Uses Python's built-in sqlite3 module to manage users and tasks.
"""

import os
import sqlite3

# Default path to tasks.db in the same folder as this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "tasks.db")

# Allowed status values for tasks
VALID_STATUSES = ("Pending", "Completed")


def get_connection(db_path=DB_PATH):
    """
    Create and return a SQLite database connection.
    Enables foreign key constraints and sets row_factory to sqlite3.Row
    so query results can be converted to dictionaries easily.
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    # Enable foreign key constraint enforcement for this connection
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path=DB_PATH):
    """
    Create the 'users' and 'tasks' tables if they do not already exist.
    Automatically creates the database file if it does not exist.
    """
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        # Create users table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # Create tasks table with a foreign key referencing users(id)
        # CHECK constraint ensures status can only be 'Pending' or 'Completed'
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'Pending' CHECK (status IN ('Pending', 'Completed')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
            """
        )

        conn.commit()
    except sqlite3.Error as e:
        print(f"Database error in init_db: {e}")
        raise
    finally:
        if conn:
            conn.close()


def add_user(name, email, password, db_path=DB_PATH):
    """
    Insert a new user into the users table.
    Returns the new user's ID if successful, or None if the email already exists.
    """
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?);
            """,
            (name, email, password),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        # Raised when a UNIQUE constraint fails (e.g., duplicate email)
        return None
    except sqlite3.Error as e:
        print(f"Database error in add_user: {e}")
        return None
    finally:
        if conn:
            conn.close()


def get_user_by_email(email, db_path=DB_PATH):
    """
    Retrieve a user's details by email.
    Returns a dictionary of user fields, or None if not found.
    """
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, name, email, password, created_at
            FROM users
            WHERE email = ?;
            """,
            (email,),
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    except sqlite3.Error as e:
        print(f"Database error in get_user_by_email: {e}")
        return None
    finally:
        if conn:
            conn.close()


def add_task(user_id, title, description="", db_path=DB_PATH):
    """
    Insert a new task for the specified user.
    Returns the new task's ID if successful, or None on error.
    """
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO tasks (user_id, title, description)
            VALUES (?, ?, ?);
            """,
            (user_id, title, description),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        print(f"Database error in add_task: {e}")
        return None
    finally:
        if conn:
            conn.close()


def get_all_tasks(user_id, db_path=DB_PATH):
    """
    Retrieve all tasks belonging to a specific user.
    Returns a list of dictionaries.
    """
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, user_id, title, description, status, created_at
            FROM tasks
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC;
            """,
            (user_id,),
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except sqlite3.Error as e:
        print(f"Database error in get_all_tasks: {e}")
        return []
    finally:
        if conn:
            conn.close()


def update_task(task_id, user_id, title, description="", status=None, db_path=DB_PATH):
    """
    Update a task's title, description, and optionally status for a specific user.
    Returns True if a task was updated, False otherwise.
    """
    if status is not None and status not in VALID_STATUSES:
        print(f"Invalid status '{status}'. Must be one of {VALID_STATUSES}.")
        return False

    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        if status is not None:
            cursor.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, status = ?
                WHERE id = ? AND user_id = ?;
                """,
                (title, description, status, task_id, user_id),
            )
        else:
            cursor.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?
                WHERE id = ? AND user_id = ?;
                """,
                (title, description, task_id, user_id),
            )

        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as e:
        print(f"Database error in update_task: {e}")
        return False
    finally:
        if conn:
            conn.close()


def update_task_status(task_id, user_id, status, db_path=DB_PATH):
    """
    Update the status of a task belonging to a specific user.
    Status must be 'Pending' or 'Completed'.
    Returns True if a task was updated, False otherwise.
    """
    if status not in VALID_STATUSES:
        print(f"Invalid status '{status}'. Must be one of {VALID_STATUSES}.")
        return False

    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE tasks
            SET status = ?
            WHERE id = ? AND user_id = ?;
            """,
            (status, task_id, user_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as e:
        print(f"Database error in update_task_status: {e}")
        return False
    finally:
        if conn:
            conn.close()


def delete_task(task_id, user_id, db_path=DB_PATH):
    """
    Delete a task belonging to a specific user.
    Returns True if a task was deleted, False otherwise.
    """
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            DELETE FROM tasks
            WHERE id = ? AND user_id = ?;
            """,
            (task_id, user_id),
        )
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as e:
        print(f"Database error in delete_task: {e}")
        return False
    finally:
        if conn:
            conn.close()


def get_task_by_id(task_id, user_id, db_path=DB_PATH):
    """
    Retrieve a single task by its ID and user_id.
    Returns a dictionary of task fields, or None if not found or not owned by user_id.
    """
    conn = None
    try:
        conn = get_connection(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, user_id, title, description, status, created_at
            FROM tasks
            WHERE id = ? AND user_id = ?;
            """,
            (task_id, user_id),
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    except sqlite3.Error as e:
        print(f"Database error in get_task_by_id: {e}")
        return None
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    # Initialize the default tasks.db when running database.py directly
    init_db()
    print(f"Database initialized at: {DB_PATH}")
