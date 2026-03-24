from copy import deepcopy
from typing import Any, Dict, List


MAX_HISTORY = 8

DEFAULT_STATE: Dict[str, Any] = {
    "active_intent": None,
    "last_intent": None,
    "slots": {},
    "customer_profile": {},
    "history": [],
}

_sessions: Dict[str, Dict[str, Any]] = {}


def get_state(session_id: str = "default") -> Dict[str, Any]:
    if session_id not in _sessions:
        _sessions[session_id] = deepcopy(DEFAULT_STATE)
    return _sessions[session_id]


def save_turn(
    session_id: str,
    user_message: str,
    bot_message: str,
    intent: str | None,
    extracted_slots: Dict[str, Any],
) -> Dict[str, Any]:
    state = get_state(session_id)
    state["history"].append(
        {
            "user": user_message,
            "bot": bot_message,
            "intent": intent,
            "slots": deepcopy(extracted_slots),
        }
    )
    state["history"] = state["history"][-MAX_HISTORY:]
    if intent:
        state["last_intent"] = intent
    return state


def update_slots(session_id: str, new_slots: Dict[str, Any]) -> Dict[str, Any]:
    state = get_state(session_id)
    state["slots"].update({k: v for k, v in new_slots.items() if v})
    return state["slots"]


def set_active_intent(session_id: str, intent: str | None) -> None:
    state = get_state(session_id)
    state["active_intent"] = intent


def clear_active_context(session_id: str, preserve_profile: bool = True) -> None:
    state = get_state(session_id)
    profile = state["customer_profile"] if preserve_profile else {}
    state["active_intent"] = None
    state["slots"] = {}
    state["customer_profile"] = profile


def merge_customer_profile(session_id: str, profile_data: Dict[str, Any]) -> Dict[str, Any]:
    state = get_state(session_id)
    state["customer_profile"].update({k: v for k, v in profile_data.items() if v})
    return state["customer_profile"]


def get_recent_history(session_id: str = "default") -> List[Dict[str, Any]]:
    return get_state(session_id)["history"]
