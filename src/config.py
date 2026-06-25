"""Central configuration.

The LLM is intentionally swappable from one place so you can develop cheaply
on Haiku and switch to a stronger model for the final demo by changing a single
environment variable (or this default).

Set these in a .env file in the project root (see .env.example):
    ANTHROPIC_API_KEY=sk-ant-...
    GARAGE_MODEL=anthropic/claude-haiku-4-5
"""

import os

from dotenv import load_dotenv

load_dotenv()

# --- LLM ---------------------------------------------------------------------
# CrewAI uses LiteLLM under the hood, so the model string is "provider/model".
# Cheap default for development. For the final demo, set GARAGE_MODEL in .env to
# a stronger model, e.g. anthropic/claude-sonnet-4-6 or anthropic/claude-opus-4-8.
MODEL = os.getenv("GARAGE_MODEL", "anthropic/claude-haiku-4-5")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# --- Business identity (used in the agent persona and the UI) ----------------
GARAGE_NAME = "AutoCare Garage"

# --- Paths -------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE_DIR = os.path.join(BASE_DIR, "knowledge")
CHROMA_DIR = os.path.join(BASE_DIR, ".chroma")
BOOKINGS_FILE = os.path.join(BASE_DIR, "bookings.json")


def require_api_key() -> str:
    """Return the Anthropic API key or raise a clear error if it's missing."""
    if not ANTHROPIC_API_KEY:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Create a .env file in the project "
            "root with: ANTHROPIC_API_KEY=sk-ant-...  (see .env.example)"
        )
    return ANTHROPIC_API_KEY
