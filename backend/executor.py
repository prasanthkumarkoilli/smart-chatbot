from typing import Any, Dict, List


FLOW_CONFIG: Dict[str, Dict[str, Any]] = {
    "track_order": {
        "required_slots": ["order_id"],
        "slot_prompts": {
            "order_id": "Please share your order ID so I can check the latest delivery status.",
        },
    },
    "cancel_order": {
        "required_slots": ["order_id", "confirmation"],
        "slot_prompts": {
            "order_id": "I can help cancel it. Please share the order ID first.",
            "confirmation": "I found the order. Would you like me to confirm the cancellation request?",
        },
    },
    "refund_request": {
        "required_slots": ["order_id", "reason"],
        "slot_prompts": {
            "order_id": "Please send the order ID for the refund request.",
            "reason": "What issue should I mention for the refund request?",
        },
    },
    "update_address": {
        "required_slots": ["order_id", "new_address"],
        "slot_prompts": {
            "order_id": "Please share the order ID linked to the shipment.",
            "new_address": "Please send the full new delivery address, including street and landmark if needed.",
        },
    },
}


def _next_missing_slot(intent: str, slots: Dict[str, Any]) -> str | None:
    config = FLOW_CONFIG.get(intent, {})
    for slot in config.get("required_slots", []):
        if not slots.get(slot):
            return slot
    return None


def _history_summary(history: List[Dict[str, Any]]) -> List[str]:
    return [f"User: {turn['user']} | Bot: {turn['bot']}" for turn in history[-3:]]


def executor(plan: Dict[str, Any], state: Dict[str, Any]) -> Dict[str, Any]:
    intent = plan["intent"]
    slots = dict(state.get("slots", {}))
    slots.update(plan.get("entities", {}))
    history = state.get("history", [])

    if intent == "greeting":
        return {
            "response": "Hello! I can help with order tracking, cancellations, refunds, address changes, or connecting you to an agent.",
            "intent": "greeting",
            "slots": slots,
            "active_intent": None,
            "resolved": False,
        }

    if intent == "speak_to_agent":
        return {
            "response": "I’m escalating this to a support agent. Please share your email address if you want the team to follow up there as well.",
            "intent": "speak_to_agent",
            "slots": slots,
            "active_intent": "speak_to_agent",
            "resolved": False,
        }

    if intent in FLOW_CONFIG:
        missing_slot = _next_missing_slot(intent, slots)
        if missing_slot:
            return {
                "response": FLOW_CONFIG[intent]["slot_prompts"][missing_slot],
                "intent": intent,
                "slots": slots,
                "active_intent": intent,
                "resolved": False,
            }

        if intent == "track_order":
            return {
                "response": f"Order {slots['order_id']} is in transit and is expected to arrive within 2 business days.",
                "intent": intent,
                "slots": slots,
                "active_intent": None,
                "resolved": True,
            }

        if intent == "cancel_order":
            if slots.get("confirmation") == "yes":
                return {
                    "response": f"Your cancellation request for order {slots['order_id']} has been created. You’ll receive a confirmation shortly.",
                    "intent": intent,
                    "slots": slots,
                    "active_intent": None,
                    "resolved": True,
                }
            return {
                "response": "No problem. I’ve kept the order active. Let me know if you want anything else.",
                "intent": intent,
                "slots": slots,
                "active_intent": None,
                "resolved": True,
            }

        if intent == "refund_request":
            return {
                "response": f"I’ve created a refund request for order {slots['order_id']}. Reason noted: {slots['reason']}",
                "intent": intent,
                "slots": slots,
                "active_intent": None,
                "resolved": True,
            }

        if intent == "update_address":
            return {
                "response": f"The delivery address for order {slots['order_id']} has been updated to: {slots['new_address']}",
                "intent": intent,
                "slots": slots,
                "active_intent": None,
                "resolved": True,
            }

    recent = _history_summary(history)
    follow_up = ""
    if recent:
        follow_up = f" Based on our recent conversation: {'; '.join(recent)}."

    return {
        "response": "I can help with order tracking, cancellations, refunds, address changes, or agent escalation." + follow_up,
        "intent": "general",
        "slots": slots,
        "active_intent": None,
        "resolved": False,
    }
