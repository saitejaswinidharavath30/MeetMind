import sqlite3
import os

DATABASE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "database.db"
)


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            organization TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS meetings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            date TEXT,
            time TEXT,
            contact_id INTEGER,
            agenda TEXT,
            notes TEXT,
            FOREIGN KEY(contact_id) REFERENCES contacts(id)
        )
    """)

    conn.commit()
    conn.close()
