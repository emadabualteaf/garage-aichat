"""The MechanicGPT service-advisor agent (CrewAI).

Exposes `reply(history, user_message, variant=...)` which the Streamlit app calls
each turn. Conversation memory is handled by passing the recent history into the
task.

The prompt lives in `src/prompts.py` as two variants (`v1_naive`,
`v2_engineered`) so we can A/B test prompt engineering with the eval suite. The
app and evals default to the engineered prompt; pass `variant="v1_naive"` to
measure the "before".
"""

from crewai import Agent, Crew, LLM, Task

from . import config
from .booking import next_open_days
from .prompts import DEFAULT_VARIANT, VARIANTS
from .tools import book_appointment, check_availability, search_knowledge


def build_agent(variant: str = DEFAULT_VARIANT) -> Agent:
    spec = VARIANTS[variant]
    llm = LLM(model=config.MODEL, api_key=config.require_api_key())
    return Agent(
        role=spec["role"].format(garage=config.GARAGE_NAME),
        goal=spec["goal"],
        backstory=spec["backstory"],
        tools=[search_knowledge, check_availability, book_appointment],
        llm=llm,
        verbose=False,
        max_iter=8,
    )


def reply(history: list[dict], user_message: str, variant: str = DEFAULT_VARIANT) -> str:
    """Generate the advisor's reply to the latest customer message.

    `history` is a list of {"role": "user"|"assistant", "content": str} dicts
    representing the conversation so far (excluding the latest message).
    `variant` selects the prompt variant (see src/prompts.py).
    """
    spec = VARIANTS[variant]
    agent = build_agent(variant)

    task = Task(
        description=spec["task"](history, user_message, next_open_days(5)),
        expected_output=(
            "A helpful, concise reply to the customer's latest message — including a "
            "triage and estimate range when relevant, and next steps toward booking."
        ),
        agent=agent,
    )

    crew = Crew(agents=[agent], tasks=[task], verbose=False)
    result = crew.kickoff()
    return str(result).strip()
