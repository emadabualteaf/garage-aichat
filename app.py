"""MechanicGPT — Streamlit chat UI.

Run with:  .\.venv\Scripts\streamlit run app.py
"""

import streamlit as st

from src import config
from src.agent import reply

st.set_page_config(page_title="MechanicGPT", page_icon="🚗", layout="centered")

st.title("🚗 MechanicGPT")
st.caption(f"AI service advisor for {config.GARAGE_NAME} — describe your car problem and I'll help.")

# --- conversation memory lives in session state ------------------------------
if "history" not in st.session_state:
    st.session_state.history = []

# replay the conversation
for turn in st.session_state.history:
    with st.chat_message(turn["role"]):
        st.markdown(turn["content"])

# show a friendly opener before any message
if not st.session_state.history:
    with st.chat_message("assistant"):
        st.markdown(
            "Hi! I'm the service advisor at **AutoCare Garage**. "
            "Tell me what's going on with your car, or ask about our services and hours."
        )

# --- handle a new message ----------------------------------------------------
user_message = st.chat_input("e.g. My brakes squeal when I stop")
if user_message:
    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        with st.spinner("Looking into it..."):
            try:
                answer = reply(st.session_state.history, user_message)
            except Exception as e:  # surface config/key errors clearly in the UI
                answer = f"⚠️ {e}"
        st.markdown(answer)

    # persist both turns to memory
    st.session_state.history.append({"role": "user", "content": user_message})
    st.session_state.history.append({"role": "assistant", "content": answer})

# --- sidebar: reset + model info ---------------------------------------------
with st.sidebar:
    st.subheader("Session")
    st.write(f"**Model:** `{config.MODEL}`")
    if st.button("Start new conversation"):
        st.session_state.history = []
        st.rerun()
