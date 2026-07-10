import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "sportsync.db")


def get_connection():
    """Create a database connection and return it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    """Create the required tables if they do not exist."""
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            workout_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            duration INTEGER NOT NULL,
            duration_unit TEXT NOT NULL,
            FOREIGN KEY (workout_id) REFERENCES workouts(id) ON DELETE CASCADE
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            workout_name TEXT NOT NULL,
            date TEXT NOT NULL,
            duration_minutes INTEGER NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()


def create_workout(name):
    """Create a new workout entry and return its ID."""
    conn = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor = conn.execute(
        "INSERT INTO workouts (name, created_at) VALUES (?, ?)",
        (name, now),
    )
    workout_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return workout_id


def add_activity(workout_id, name, duration, duration_unit):
    """Store one activity under a workout."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO activities (workout_id, name, duration, duration_unit) VALUES (?, ?, ?, ?)",
        (workout_id, name, duration, duration_unit),
    )
    conn.commit()
    conn.close()


def list_workouts():
    """Return all saved workouts."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM workouts ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def get_workout_activities(workout_id):
    """Fetch all activities for a given workout."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM activities WHERE workout_id = ? ORDER BY id ASC",
        (workout_id,),
    ).fetchall()
    conn.close()
    return rows


def save_history(workout_name, duration_minutes, completed):
    """Save a workout record to the history table."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO history (workout_name, date, duration_minutes, completed) VALUES (?, ?, ?, ?)",
        (workout_name, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), duration_minutes, int(completed)),
    )
    conn.commit()
    conn.close()


def get_history():
    """Return all workout history entries."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM history ORDER BY id DESC").fetchall()
    conn.close()
    return rows
