"""CrewAI tools the agent can call.

Three tools give the agent its real abilities:
  - search_knowledge: RAG over the garage knowledge base (symptoms/services/FAQ)
  - check_availability: list open appointment slots for a date
  - book_appointment: actually book a slot
"""

from crewai.tools import tool

from . import booking, rag


@tool("search_knowledge")
def search_knowledge(query: str) -> str:
    """Search the garage knowledge base for information about a car symptom,
    its likely cause, a service price/time, or a general FAQ (hours, policies).
    Always use this before triaging a problem or quoting a price."""
    return rag.search(query)


@tool("check_availability")
def check_availability(date: str) -> str:
    """Check open appointment slots for a given date. The date must be in
    YYYY-MM-DD format. Returns the list of available times, or a note if closed."""
    result = booking.available_slots(date)
    if not result.get("ok"):
        return f"Error: {result.get('error')}"
    if not result["slots"]:
        return f"No slots on {date}. {result.get('note', '')}".strip()
    return f"Open slots on {date}: {', '.join(result['slots'])}"


@tool("book_appointment")
def book_appointment(date: str, time: str, customer: str, car: str, issue: str) -> str:
    """Book an appointment. Requires the date (YYYY-MM-DD), time (HH:MM, 24h),
    the customer's name, their car (make/model/year if known), and a short
    description of the issue. Only call this once you have confirmed all details
    with the customer."""
    result = booking.book(date, time, customer, car, issue)
    if not result.get("ok"):
        return f"Could not book: {result.get('error')}"
    return result["confirmation"]
