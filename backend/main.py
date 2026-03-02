from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from agent.graph import app as agent_app
from agent.memory import init_db, add_message, get_history

init_db()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all origins (local dev)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    session_id: str
    message: str

@app.post("/chat")
def chat(req: ChatRequest):

    # 🔴 MEMORY DELETE COMMAND
    if req.message.lower().strip() in ["clear memory", "delete chat", "reset"]:
        clear_session(req.session_id)
        return {"response": "✅ Conversation memory cleared."}

    history = get_history(req.session_id)

    add_message(req.session_id, "user", req.message)

    result = agent_app.invoke({
        "input": req.message,
        "history": history
    })

    answer = result.get("final_answer") or result.get("answer") or "No response generated."
    add_message(req.session_id, "agent", answer)

    return {"response": answer}