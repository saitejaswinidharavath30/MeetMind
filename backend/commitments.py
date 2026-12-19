
import sqlite3
from datetime import datetime

DB_NAME = "meetmind.db"


# 1. Create commitments table
def create_table():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS commitments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contact_name TEXT NOT NULL,
            task TEXT NOT NULL,
            deadline TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


# 2. Add commitment with validation
def add_commitment(contact_name, task, deadline):

    if not contact_name or not contact_name.strip():
        raise ValueError("Contact name cannot be empty")

    if not task or not task.strip():
        raise ValueError("Task cannot be empty")

    try:
        datetime.strptime(deadline, "%Y-%m-%d")
    except (ValueError, TypeError):
        raise ValueError("Deadline must be in YYYY-MM-DD format")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO commitments
        (contact_name, task, deadline, status, created_at)
        VALUES (?, ?, ?, 'Pending', ?)
    """, (
        contact_name.strip(),
        task.strip(),
        deadline,
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()

    return "Commitment added successfully!"


# 3. Get all commitments
def get_commitments():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM commitments")
    rows = cursor.fetchall()

    conn.close()
    return rows


# 4. Complete commitment
def complete_commitment(commitment_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE commitments
        SET status = 'Completed'
        WHERE id = ?
    """, (commitment_id,))

    conn.commit()
    updated = cursor.rowcount
    conn.close()

    return updated > 0


# 5. Get pending commitments
def get_pending_commitments():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM commitments
        WHERE status = 'Pending'
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows


# 6. Get overdue commitments
def get_overdue_commitments():
    today = datetime.now().date().isoformat()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM commitments
        WHERE deadline < ?
        AND status = 'Pending'
    """, (today,))

    rows = cursor.fetchall()
    conn.close()

    return rows


# 7. Delete commitment
def delete_commitment(commitment_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM commitments
        WHERE id = ?
    """, (commitment_id,))

    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    return deleted > 0
