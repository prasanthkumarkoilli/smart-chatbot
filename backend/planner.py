import re
from typing import Any, Dict


INTENT_KEYWORDS = {
    "track_order": ["track", "where is", "delivery", "shipment", "order status", "my order"],
    "cancel_order": ["cancel", "stop order", "don't want", "do not want"],
    "refund_request": ["refund", "money back", "return", "charged twice"],
    "update_address": ["change address", "update address", "wrong address", "ship to"],
    "speak_to_agent": ["agent", "human", "representative", "support executive"],
    "greeting": ["hi", "hello", "hey", "good morning", "good evening"],
}

YES_WORDS = {"yes", "yeah", "yep", "confirm", "sure", "please do", "go ahead"}
NO_WORDS = {"no", "nope", "don't", "do not", "not now", "cancel that"}


def _extract_entities(user_input: str) -> Dict[str, Any]:
    lowered = user_input.lower()
    order_match = re.search(r"\b(?:ord[-\s]?)?([a-z0-9]{5,12})\b", lowered)
    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", user_input)

    entities: Dict[str, Any] = {}

    if order_match and any(char.isdigit() for char in order_match.group(1)):
        entities["order_id"] = order_match.group(1).upper()

    if email_match:
        entities["email"] = email_match.group(0)

    if any(token in lowered for token in ["because", "due to", "reason"]):
        entities["reason"] = user_input.strip()

    if any(token in lowered for token in ["street", "road", "lane", "avenue", "address", "apartment", "flat"]):
        entities["new_address"] = user_input.strip()

    if lowered.strip() in YES_WORDS:
        entities["confirmation"] = "yes"
    elif lowered.strip() in NO_WORDS:
        entities["confirmation"] = "no"

    return entities


def planner(user_input: str, state: Dict[str, Any]) -> Dict[str, Any]:
    lowered = user_input.lower().strip()
    scores = {intent: 0 for intent in INTENT_KEYWORDS}

    for intent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in lowered:
                scores[intent] += 1

    intent = max(scores, key=scores.get)
    confidence = scores[intent]
    active_intent = state.get("active_intent")

    if confidence == 0 and active_intent:
        intent = active_intent
    elif confidence == 0 and state.get("last_intent") and len(lowered.split()) <= 5:
        intent = state["last_intent"]
    elif confidence == 0:
        intent = "general"

    return {
        "intent": intent,
        "confidence": confidence,
        "entities": _extract_entities(user_input),
        "raw_message": user_input,
    }
