"""
Hindsight memory layer for MeetMind.

Install:
    pip install -r requirements.txt

Required environment variables:
    HINDSIGHT_API_KEY
Optional:
    HINDSIGHT_BASE_URL (defaults to Hindsight Cloud)
    HINDSIGHT_BANK_ID (defaults to meetmind)
"""

import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from hindsight_client import Hindsight


class HindsightMemory:
    """Create and use one persistent Hindsight memory bank for MeetMind."""

    def __init__(
        self,
        bank_id: Optional[str] = None,
        bank_name: str = "MeetMind Meeting Memory",
    ) -> None:
        api_key = os.getenv("HINDSIGHT_API_KEY")
        if not api_key:
            raise ValueError(
                "HINDSIGHT_API_KEY is missing. Add it to your local .env file."
            )

        base_url = os.getenv(
            "HINDSIGHT_BASE_URL",
            "https://api.hindsight.vectorize.io",
        )
        self.bank_id = bank_id or os.getenv("HINDSIGHT_BANK_ID", "meetmind")
        self.client = Hindsight(base_url=base_url, api_key=api_key)

        # Create the bank once. If it already exists, Hindsight may report that
        # fact as an API error; in that case, keep using the configured bank.
        try:
            self.client.create_bank(
                bank_id=self.bank_id,
                name=bank_name,
                mission=(
                    "Remember business meeting history, commitments, open tasks, "
                    "contact context, and preparation preferences for MeetMind."
                ),
                disposition={
                    "skepticism": 3,
                    "literalism": 3,
                    "empathy": 3,
                },
            )
        except Exception as exc:
            message = str(exc).lower()
            already_exists = any(
                phrase in message
                for phrase in ("already exists", "bank exists", "409", "conflict")
            )
            if not already_exists:
                self.client.close()
                raise RuntimeError(
                    f"Could not create or access Hindsight bank '{self.bank_id}': {exc}"
                ) from exc

    @staticmethod
    def _meeting_text(meeting: Dict[str, Any]) -> str:
        """Convert meeting fields into a clear, searchable memory."""
        fields = [
            ("Meeting title", meeting.get("title")),
            ("Contact", meeting.get("contact")),
            ("Company", meeting.get("company")),
            ("Meeting date", meeting.get("date")),
            ("Meeting type", meeting.get("meeting_type")),
            ("Discussion", meeting.get("discussion") or meeting.get("notes")),
            ("Decisions", meeting.get("decisions")),
            ("Promises made by our team", meeting.get("our_commitments")),
            ("Promises made by contact", meeting.get("contact_commitments")),
            ("Open action items", meeting.get("action_items")),
            ("Missed follow-ups", meeting.get("missed_follow_ups")),
            ("Outcome", meeting.get("outcome")),
            ("Preparation preferences", meeting.get("preparation_preferences")),
        ]

        lines = ["MeetMind meeting record:"]
        for label, value in fields:
            if value is not None and str(value).strip():
                lines.append(f"{label}: {value}")

        lines.append(
            f"Recorded at: {datetime.now(timezone.utc).isoformat()}"
        )
        return "\n".join(lines)

    def store_meeting(self, meeting: Dict[str, Any]) -> str:
        """
        Store a completed meeting in Hindsight using retain().

        Pass a dictionary with fields such as title, contact, company, date,
        discussion/notes, decisions, action_items, and missed_follow_ups.
        """
        if not isinstance(meeting, dict):
            raise TypeError("meeting must be a dictionary")

        contact = meeting.get("contact", "unknown contact")
        title = meeting.get("title", "Untitled meeting")
        content = self._meeting_text(meeting)

        self.client.retain(
            bank_id=self.bank_id,
            content=content,
            context=f"Business meeting: {title} with {contact}",
            metadata={
                "source": "meetmind",
                "record_type": "meeting",
                "contact": str(contact),
                "meeting_title": str(title),
            },
            retain_async=False,
        )
        return f"Meeting memory stored for {contact}: {title}"

    def recall_meetings(
        self,
        contact: str,
        extra_context: str = "",
        max_tokens: int = 3000,
    ) -> List[Dict[str, str]]:
        """Retrieve relevant memories for a contact using recall()."""
        query = (
            f"Previous meetings and interactions with {contact}. "
            "Find discussion topics, decisions, commitments, unresolved action "
            "items, missed follow-ups, outcomes, and communication preferences. "
            f"{extra_context}"
        ).strip()

        response = self.client.recall(
            bank_id=self.bank_id,
            query=query,
            max_tokens=max_tokens,
            budget="mid",
        )

        memories: List[Dict[str, str]] = []
        for item in getattr(response, "results", []) or []:
            memories.append({
                "type": str(getattr(item, "type", "memory")),
                "text": str(getattr(item, "text", item)),
            })
        return memories

    def reflect_for_meeting(
        self,
        contact: str,
        meeting_goal: str,
        agenda: str = "",
    ) -> str:
        """Use Hindsight reflect() to reason over a contact's history."""
        query = (
            f"Prepare a business meeting with {contact}. Meeting goal: {meeting_goal}. "
            "Use remembered interactions to identify the relationship context, "
            "important previous discussion points, promises made by both sides, "
            "overdue or missed follow-ups, unresolved questions, risks, and "
            "recommended next steps. Do not invent facts. Clearly say when "
            "information is unknown."
        )
        context = f"Upcoming meeting agenda: {agenda}" if agenda else None

        response = self.client.reflect(
            bank_id=self.bank_id,
            query=query,
            context=context,
            budget="mid",
        )
        return str(getattr(response, "text", response))

    def close(self) -> None:
        """Close the underlying Hindsight client."""
        self.client.close()
