"""
engine/context.py
=================
Session-Based Dialogue State Tracking and Working Memory.

Viva Explanation:
In symbolic conversational systems, dialogue state tracking (DST) maintains continuity.
A stateless rule engine would forget the topic on every turn. This module maintains an
in-memory session state dictionary keyed by session_id:
- 'slots': Cumulative slots collected so far (e.g. current programme, category, hostel_type).
- 'last_intent': The previous turn's intent to support elliptical follow-up questions
  (e.g., "fees for BCA" followed by "what about MBA?").
- 'pending_intent': An intent that was triggered but couldn't be fulfilled because an
  essential slot was missing (e.g. user asks "what are the fees?" without specifying a course).
- 'history': List of recent turns (user query + bot response).
"""

from typing import Dict, Any

# In-memory session store: session_id -> state dict
SESSION_STORE: Dict[str, Dict[str, Any]] = {}


def get_default_state() -> Dict[str, Any]:
    """Returns a fresh dialogue state."""
    return {
        "last_intent": None,
        "pending_intent": None,
        "slots": {},
        "history": []
    }


def get_context(session_id: str) -> Dict[str, Any]:
    """Retrieve existing session context or initialize a fresh one."""
    if not session_id:
        return get_default_state()
    if session_id not in SESSION_STORE:
        SESSION_STORE[session_id] = get_default_state()
    return SESSION_STORE[session_id]


def update_context(session_id: str,
                   detected_intent: str,
                   new_slots: dict,
                   pending_intent: str = None,
                   user_message: str = "",
                   bot_response: str = "") -> Dict[str, Any]:
    """
    Updates the session context with newly extracted slots and history.
    """
    state = get_context(session_id)

    # Merge newly discovered slots into persistent slots
    for k, v in new_slots.items():
        if v:
            state["slots"][k] = v

    if detected_intent and detected_intent != "fallback":
        state["last_intent"] = detected_intent

    state["pending_intent"] = pending_intent

    # Record turn history (keep last 10 turns)
    state["history"].append({
        "user": user_message,
        "bot": bot_response,
        "intent": detected_intent
    })
    if len(state["history"]) > 10:
        state["history"].pop(0)

    SESSION_STORE[session_id] = state
    return state


def reset_context(session_id: str) -> None:
    """Clear dialogue state on 'start over' or reset command."""
    if session_id in SESSION_STORE:
        SESSION_STORE[session_id] = get_default_state()
