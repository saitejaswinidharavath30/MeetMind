
from .database import get_connection


# Add a new contact
def add_contact(name, email, phone, organization):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO contacts (name, email, phone, organization)
        VALUES (?, ?, ?, ?)
    """, (name, email, phone, organization))

    conn.commit()
    contact_id = cursor.lastrowid
    conn.close()

    return contact_id


# Get all contacts
def get_contacts():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM contacts")

    contacts = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return contacts


# Delete a contact
def delete_contact(contact_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "DELETE FROM contacts WHERE id = ?",
            (contact_id,)
        )

        deleted = cursor.rowcount > 0

        conn.commit()
        return deleted

    finally:
        conn.close()


# Add a meeting
def add_meeting(title, date, time, contact_id, agenda, notes):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO meetings
        (title, date, time, contact_id, agenda, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, date, time, contact_id, agenda, notes))

    conn.commit()
    meeting_id = cursor.lastrowid
    conn.close()

    return meeting_id


# Get all meetings
def get_meetings():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT meetings.*, contacts.name AS contact_name
        FROM meetings
        LEFT JOIN contacts
        ON meetings.contact_id = contacts.id
    """)

    meetings = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return meetings


# Get one meeting by ID
def get_meeting_by_id(meeting_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT meetings.*, contacts.name AS contact_name
        FROM meetings
        LEFT JOIN contacts
        ON meetings.contact_id = contacts.id
        WHERE meetings.id = ?
    """, (meeting_id,))

    row = cursor.fetchone()

    conn.close()

    return dict(row) if row else None
