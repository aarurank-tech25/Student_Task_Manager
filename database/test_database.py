"""
Unit tests for database.py using a temporary SQLite database.
"""

import os
import tempfile
import unittest

import database


class TestDatabase(unittest.TestCase):
    def setUp(self):
        """Create a fresh temporary database before each test."""
        self.temp_fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        os.close(self.temp_fd)
        database.init_db(db_path=self.temp_db_path)

    def tearDown(self):
        """Remove the temporary database after each test."""
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

    def test_1_user_creation(self):
        """Test creating a new user."""
        user_id = database.add_user(
            "Alice", "alice@example.com", "hashed_pw_123", db_path=self.temp_db_path
        )
        self.assertIsNotNone(user_id)
        self.assertIsInstance(user_id, int)

    def test_2_duplicate_email_handling(self):
        """Test that inserting a duplicate email returns None and does not crash."""
        first_id = database.add_user(
            "Alice", "alice@example.com", "pw1", db_path=self.temp_db_path
        )
        duplicate_id = database.add_user(
            "Alice Clone", "alice@example.com", "pw2", db_path=self.temp_db_path
        )
        self.assertIsNotNone(first_id)
        self.assertIsNone(duplicate_id)

    def test_3_user_retrieval(self):
        """Test retrieving a user by email."""
        database.add_user(
            "Bob", "bob@example.com", "secret_pw", db_path=self.temp_db_path
        )
        user = database.get_user_by_email("bob@example.com", db_path=self.temp_db_path)
        self.assertIsNotNone(user)
        self.assertEqual(user["name"], "Bob")
        self.assertEqual(user["email"], "bob@example.com")
        self.assertEqual(user["password"], "secret_pw")

        missing = database.get_user_by_email(
            "nobody@example.com", db_path=self.temp_db_path
        )
        self.assertIsNone(missing)

    def test_4_task_creation(self):
        """Test creating a task for an existing user."""
        user_id = database.add_user(
            "Charlie", "charlie@example.com", "pw", db_path=self.temp_db_path
        )
        task_id = database.add_task(
            user_id,
            "Finish math homework",
            "Complete exercises 1-10",
            db_path=self.temp_db_path,
        )
        self.assertIsNotNone(task_id)

        task = database.get_task_by_id(task_id, user_id, db_path=self.temp_db_path)
        self.assertIsNotNone(task)
        self.assertEqual(task["title"], "Finish math homework")
        self.assertEqual(task["status"], "Pending")

    def test_5_retrieving_user_tasks(self):
        """Test retrieving all tasks belonging to a user."""
        user_id = database.add_user(
            "Dana", "dana@example.com", "pw", db_path=self.temp_db_path
        )
        database.add_task(user_id, "Task 1", "First task", db_path=self.temp_db_path)
        database.add_task(user_id, "Task 2", "Second task", db_path=self.temp_db_path)

        tasks = database.get_all_tasks(user_id, db_path=self.temp_db_path)
        self.assertEqual(len(tasks), 2)
        titles = {t["title"] for t in tasks}
        self.assertEqual(titles, {"Task 1", "Task 2"})

    def test_6_updating_task_status(self):
        """Test updating a task's status to Completed and rejecting invalid statuses."""
        user_id = database.add_user(
            "Eve", "eve@example.com", "pw", db_path=self.temp_db_path
        )
        task_id = database.add_task(
            user_id, "Read chapter 3", "Biology", db_path=self.temp_db_path
        )

        updated = database.update_task_status(
            task_id, user_id, "Completed", db_path=self.temp_db_path
        )
        self.assertTrue(updated)

        task = database.get_task_by_id(task_id, user_id, db_path=self.temp_db_path)
        self.assertEqual(task["status"], "Completed")

        # Invalid status should return False and leave status unchanged
        invalid = database.update_task_status(
            task_id, user_id, "In Progress", db_path=self.temp_db_path
        )
        self.assertFalse(invalid)

    def test_7_deleting_tasks(self):
        """Test deleting a task owned by the user."""
        user_id = database.add_user(
            "Frank", "frank@example.com", "pw", db_path=self.temp_db_path
        )
        task_id = database.add_task(
            user_id, "Submit lab report", "Due Friday", db_path=self.temp_db_path
        )

        deleted = database.delete_task(task_id, user_id, db_path=self.temp_db_path)
        self.assertTrue(deleted)

        task = database.get_task_by_id(task_id, user_id, db_path=self.temp_db_path)
        self.assertIsNone(task)

    def test_8_prevent_cross_user_access(self):
        """Test that one user cannot view, update, or delete another user's task."""
        user1_id = database.add_user(
            "User One", "u1@example.com", "pw1", db_path=self.temp_db_path
        )
        user2_id = database.add_user(
            "User Two", "u2@example.com", "pw2", db_path=self.temp_db_path
        )

        task_id = database.add_task(
            user1_id, "User 1 Private Task", "Secret", db_path=self.temp_db_path
        )

        # User 2 should not see User 1's task in get_all_tasks or get_task_by_id
        self.assertEqual(database.get_all_tasks(user2_id, db_path=self.temp_db_path), [])
        self.assertIsNone(
            database.get_task_by_id(task_id, user2_id, db_path=self.temp_db_path)
        )

        # User 2 should not be able to update or delete User 1's task
        self.assertFalse(
            database.update_task_status(
                task_id, user2_id, "Completed", db_path=self.temp_db_path
            )
        )
        self.assertFalse(
            database.delete_task(task_id, user2_id, db_path=self.temp_db_path)
        )

        # User 1's task should still exist and remain Pending
        task = database.get_task_by_id(task_id, user1_id, db_path=self.temp_db_path)
        self.assertIsNotNone(task)
        self.assertEqual(task["status"], "Pending")


if __name__ == "__main__":
    unittest.main(verbosity=2)
