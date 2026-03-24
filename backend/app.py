from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from executor import FLOW_CONFIG, executor
from memory import (
    clear_active_context,
    get_recent_history,
    get_state,
    merge_customer_profile,
    save_turn,
    set_active_intent,
    update_slots,
)
from planner import planner
from validator import validate


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


app = FastAPI(title="Context-Aware Support Chatbot")
FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/style.css")
def styles():
    return FileResponse(FRONTEND_DIR / "style.css")


@app.get("/app.js")
def script():
    return FileResponse(FRONTEND_DIR / "app.js")


@app.get("/conversation-flow")
def conversation_flow():
    return {
        "supported_intents": list(FLOW_CONFIG.keys()) + ["speak_to_agent", "general", "greeting"],
        "flow_design": FLOW_CONFIG,
    }


@app.get("/context/{session_id}")
def context(session_id: str):
    return get_state(session_id)


@app.post("/chat")
async def chat(data: ChatRequest):
    state = get_state(data.session_id)
    plan = planner(data.message, state)
    merge_customer_profile(data.session_id, {"email": plan["entities"].get("email")})
    update_slots(data.session_id, plan["entities"])

    latest_state = get_state(data.session_id)
    result = executor(plan, latest_state)

    if validate(result):
        set_active_intent(data.session_id, result["active_intent"])
        update_slots(data.session_id, result["slots"])
        save_turn(
            data.session_id,
            data.message,
            result["response"],
            result["intent"],
            result["slots"],
        )
        if result["resolved"]:
            clear_active_context(data.session_id)

    final_state = get_state(data.session_id)
    return {
        "response": result["response"],
        "intent": result["intent"],
        "active_intent": final_state["active_intent"],
        "slots": final_state["slots"],
        "history": get_recent_history(data.session_id),
    }
