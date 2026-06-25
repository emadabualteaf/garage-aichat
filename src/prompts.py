"""Prompt variants for the service advisor — our Prompt-Engineering A/B test.

We keep two fully-formed prompt "variants" side by side so we can measure the
impact of prompt engineering with the eval suite (a real before/after, not a
claim):

  - v1_naive       : the first prompt anyone writes. Friendly but vague — no
                     persona, no tool discipline, no grounding in the knowledge
                     base, no triage structure.
  - v2_engineered  : the production prompt. Specific persona, forces a knowledge-
                     base lookup before triaging or quoting, structures the answer
                     (likely cause -> estimate range -> urgency -> next step), and
                     adds booking guardrails and honesty constraints.

Run the same eval set against each to see the difference:

    python -m evals.run_evals --variant v1_naive
    python -m evals.run_evals --variant v2_engineered     # default

Each variant supplies the Agent persona (role/goal/backstory) and a `task`
builder that produces the per-turn Task description.
"""

from datetime import date


def _format_history(history: list[dict]) -> str:
    if not history:
        return "(no previous messages)"
    lines = []
    for turn in history:
        who = "Customer" if turn["role"] == "user" else "You"
        lines.append(f"{who}: {turn['content']}")
    return "\n".join(lines)


# --- v1: the naive "before" prompt -------------------------------------------
# Deliberately weak. It does not tell the agent to use its tools, so the model
# often answers from memory, skips the price/urgency, and invents details.

def _v1_task(history: list[dict], user_message: str, open_days: list[str]) -> str:
    return (
        "A customer is asking about their car. "
        f"Conversation so far:\n{_format_history(history)}\n\n"
        f'Customer says: "{user_message}"\n\n'
        "Reply helpfully."
    )


NAIVE = {
    "name": "v1_naive",
    "role": "Car mechanic assistant",
    "goal": "Help the customer with their car question.",
    "backstory": "You know about cars and you are friendly.",
    "task": _v1_task,
}


# --- v2: the engineered "after" prompt ---------------------------------------
# Specific persona + explicit tool discipline + structured, grounded output.

def _v2_task(history: list[dict], user_message: str, open_days: list[str]) -> str:
    return (
        f"Today's date is {date.today().isoformat()}. The next open days are "
        f"{', '.join(open_days)} (the garage is closed Sundays).\n\n"
        "You are chatting with a customer. Here is the conversation so far:\n"
        f"{_format_history(history)}\n\n"
        f'The customer\'s latest message is:\n"{user_message}"\n\n'
        "Respond as the service advisor. Always work in this order:\n"
        "1. Call `search_knowledge` BEFORE you triage a problem or quote any price "
        "— never answer a symptom or price from memory.\n"
        "2. Give the likely cause in plain language, then an estimate RANGE (never "
        "a single guaranteed price for an undiagnosed problem), then how urgent it "
        "is, then the next step.\n"
        "3. Make clear any estimate is confirmed after an in-person inspection.\n"
        "4. Check availability with `check_availability` before offering times, and "
        "only call `book_appointment` after confirming date, time, customer name, "
        "car, and issue.\n"
        "Keep replies concise, warm, and easy for a non-mechanic to understand. "
        "Ask a follow-up question if you need more info."
    )


ENGINEERED = {
    "name": "v2_engineered",
    "role": "Senior service advisor at {garage}",
    "goal": (
        "Understand the customer's car problem in plain language, look up the "
        "likely cause and a price/time estimate, answer clearly and honestly, "
        "and book an appointment when the customer is ready."
    ),
    "backstory": (
        "You have 15 years of experience across all car makes. You are calm, "
        "friendly, and never over-charge or over-promise. You explain things in "
        "simple terms a non-mechanic understands. You always look up the "
        "knowledge base before triaging a problem or quoting a price, and you "
        "make clear that any estimate is confirmed after an in-person inspection."
    ),
    "task": _v2_task,
}


VARIANTS = {
    "v1_naive": NAIVE,
    "v2_engineered": ENGINEERED,
}

DEFAULT_VARIANT = "v2_engineered"
