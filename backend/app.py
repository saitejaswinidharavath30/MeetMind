
from flask import Flask, request, jsonify
from flask_cors import CORS

from .database import create_tables, DATABASE
from .models import (
    add_contact,
    get_contacts,
    delete_contact,
    add_meeting,
    get_meetings,
    get_meeting_by_id
)
from . import commitments


app = Flask(__name__)
CORS(app)

# Use one shared database
commitments.DB_NAME = DATABASE

# Create database tables
create_tables()
commitments.create_table()


# Home API
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "MeetMind Backend is Running!"
    })


# Add contact
@app.route("/contacts", methods=["POST"])
def create_contact():
    data = request.get_json(silent=True) or {}

    if not data.get("name"):
        return jsonify({"error": "Contact name is required"}), 400

    contact_id = add_contact(
        data["name"],
        data.get("email", ""),
        data.get("phone", ""),
        data.get("organization", "")
    )

    return jsonify({
        "message": "Contact added successfully",
        "contact_id": contact_id
    }), 201


# Get all contacts
@app.route("/contacts", methods=["GET"])
def view_contacts():
    return jsonify(get_contacts())


# Delete contact
@app.route("/contacts/<int:contact_id>", methods=["DELETE"])
def remove_contact(contact_id):
    try:
        if delete_contact(contact_id):
            return jsonify({
                "message": "Contact deleted successfully"
            })

        return jsonify({
            "error": "Contact not found"
        }), 404

    except Exception:
        return jsonify({
            "error": "Cannot delete this contact because it may be linked to meetings."
        }), 409


# Add meeting
@app.route("/meetings", methods=["POST"])
def create_meeting():
    data = request.get_json(silent=True) or {}

    if not data.get("title"):
        return jsonify({"error": "Meeting title is required"}), 400

    try:
        meeting_id = add_meeting(
            data["title"],
            data.get("date", ""),
            data.get("time", ""),
            data.get("contact_id") or None,
            data.get("agenda", ""),
            data.get("notes", "")
        )

        return jsonify({
            "message": "Meeting added successfully",
            "meeting_id": meeting_id
        }), 201

    except Exception:
        return jsonify({
            "error": "Unable to save meeting. Check contact ID."
        }), 400


# Get all meetings
@app.route("/meetings", methods=["GET"])
def view_meetings():
    return jsonify(get_meetings())


# Get one meeting
@app.route("/meetings/<int:meeting_id>", methods=["GET"])
def view_single_meeting(meeting_id):
    meeting = get_meeting_by_id(meeting_id)

    if meeting is None:
        return jsonify({"error": "Meeting not found"}), 404

    return jsonify(meeting)


# Add commitment
@app.route("/commitments", methods=["POST"])
def create_commitment():
    data = request.get_json(silent=True) or {}

    try:
        result = commitments.add_commitment(
            data.get("contact_name"),
            data.get("task"),
            data.get("deadline")
        )

        return jsonify({"message": result}), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Get all commitments
@app.route("/commitments", methods=["GET"])
def view_commitments():
    return jsonify(commitments.get_commitments())


# Get pending commitments
@app.route("/commitments/pending", methods=["GET"])
def pending_commitments():
    return jsonify(commitments.get_pending_commitments())


# Get overdue commitments
@app.route("/commitments/overdue", methods=["GET"])
def overdue_commitments():
    return jsonify(commitments.get_overdue_commitments())


# Complete commitment
@app.route("/commitments/<int:commitment_id>/complete", methods=["PUT"])
def finish_commitment(commitment_id):
    if commitments.complete_commitment(commitment_id):
        return jsonify({"message": "Commitment completed"})

    return jsonify({"error": "Commitment not found"}), 404


# Delete commitment
@app.route("/commitments/<int:commitment_id>", methods=["DELETE"])
def remove_commitment(commitment_id):
    if commitments.delete_commitment(commitment_id):
        return jsonify({"message": "Commitment deleted"})

    return jsonify({"error": "Commitment not found"}), 404


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
