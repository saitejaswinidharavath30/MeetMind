"""
MeetMind meeting preparation agent.

This module combines:
1. Hindsight recall() to retrieve past meeting memories.
2. Hindsight reflect() to reason over the remembered history.
3. Groq chat completions to write a clear, personalized preparation brief.
"""

import os
from typing import Any, Dict, Optional

from groq import Groq

from .hindsight_memory import HindsightMemory


class MeetingPreparationAgent:
    """Generate a meeting brief using Hindsight memory and Groq."""

    def __init__(
        self,
        memory: Optional[HindsightMemory] = None,
        model: Optional[str] = None,
    ) -> None:
        self.memory = memory or HindsightMemory()
        groq_key = os.getenv("GROQ_API_KEY")
        if not groq_key:
            raise ValueError(
                "GROQ_API_KEY is missing. Add it to your local .env file."
            )

        self.groq = Groq(api_key=groq_key)
        self.model = model or os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b",
        )

    def save_completed_meeting(self, meeting: Dict[str, Any]) -> str:
        """Save a completed meeting so future preparations can learn from it."""
        return self.memory.store_meeting(meeting)

    def prepare(
        self,
        contact: str,
        meeting_goal: str,
        agenda: str = "",
        meeting_date: str = "",
        additional_context: str = "",
    ) -> Dict[str, Any]:
        """
        Create a personalized preparation brief.

        Returns a dictionary containing the final brief, recalled memories,
        and Hindsight reflection for display/debugging in the application.
        """
        memories = self.memory.recall_meetings(
            contact=contact,
            extra_context=additional_context,
        )

        reflection = self.memory.reflect_for_meeting(
            contact=contact,
            meeting_goal=meeting_goal,
            agenda=agenda,
        )

        memory_text = "\n\n".join(
            f"- ({item['type']}) {item['text']}" for item in memories
        ) or "No matching memories were returned by Hindsight."

        prompt = f"""
Prepare a practical, personalized business meeting brief.

CONTACT: {contact}
MEETING GOAL: {meeting_goal}
MEETING DATE: {meeting_date or "Not provided"}
AGENDA: {agenda or "Not provided"}
ADDITIONAL CONTEXT: {additional_context or "Not provided"}

RELEVANT HINDSIGHT MEMORIES:
{memory_text}

HINDSIGHT REFLECTION:
{reflection}

Write the brief with these headings:
1. Relationship and meeting context
2. What was discussed previously
3. Promises and follow-ups (separate our commitments from the contact's)
4. Pending or missed follow-ups
5. Suggested agenda and questions
6. Recommended next steps

Rules:
- Use only the information provided above.
- Never invent meeting history, promises, dates, or outcomes.
- If something is unknown or no memory was found, say "Not available in memory".
- Make the brief concise, professional, and easy to scan.
- Tailor the suggestions to the contact's remembered context and the meeting goal.
""".strip()

        completion = self.groq.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are MeetMind, a careful business meeting preparation "
                        "assistant. Ground every factual statement in supplied "
                        "meeting history. Never fabricate details."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
        )

        brief = completion.choices[0].message.content or ""
        return {
            "contact": contact,
            "meeting_goal": meeting_goal,
            "brief": brief,
            "memories": memories,
            "hindsight_reflection": reflection,
            "memory_count": len(memories),
        }

    def close(self) -> None:
        self.memory.close()


if __name__ == "__main__":
    # Example usage:
    # Set HINDSIGHT_API_KEY and GROQ_API_KEY in your environment first.
    agent = MeetingPreparationAgent()
    try:
        result = agent.prepare(
            contact="Aarav Mehta",
            meeting_goal="Review the pilot project and agree on next steps",
            agenda="Pilot results, unresolved issues, delivery timeline",
            meeting_date="2026-12-22",
        )
        print(result["brief"])
    finally:
        agent.close()
