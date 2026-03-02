from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langchain_ollama import OllamaLLM

from agent.prompts import (
    router_prompt,
    chat_prompt,
    planner_prompt,
    executor_prompt
)

from agent.validator import validator
from agent.error_handler import error_handler

llm = OllamaLLM(model="qwen2.5:3b", temperature=0)

# -----------------------------
# STATE
# -----------------------------
class AgentState(TypedDict, total=False):
    input: str
    history: str
    route: Literal["CHAT", "TASK"]
    steps: str
    answer: str
    error_type: str
    retry_count: int
    final_answer: str
    stop: bool

# -----------------------------
# NODES
# -----------------------------
def router_node(state):
    route = (router_prompt | llm).invoke(
        {"input": state["input"]}
    ).strip().upper()

    if route not in ("CHAT", "TASK"):
        route = "TASK"

    return {**state, "route": route}

def chat_node(state):
    response = (chat_prompt | llm).invoke({
        "input": state["input"],
        "history": state["history"]
    })
    return {**state, "final_answer": response}

def planner_node(state):
    steps = (planner_prompt | llm).invoke({
        "input": state["input"],
        "history": state["history"]
    })
    return {**state, "steps": steps}

def executor_node(state):
    answer = (executor_prompt | llm).invoke({
        "steps": state["steps"]
    }).strip()
    return {**state, "answer": answer}

def route_decision(state):
    return state["route"]

def error_route(state):
    nxt = state.get("next", "END")
    if nxt == "END":
        return END
    return nxt
# -----------------------------
# GRAPH
# -----------------------------
graph = StateGraph(AgentState)

graph.add_node("ROUTER", router_node)
graph.add_node("CHAT", chat_node)
graph.add_node("PLANNER", planner_node)
graph.add_node("EXECUTOR", executor_node)
graph.add_node("VALIDATOR", validator)
graph.add_node("ERROR_HANDLER", error_handler)

graph.set_entry_point("ROUTER")

graph.add_conditional_edges(
    "ROUTER",
    route_decision,
    {"CHAT": "CHAT", "TASK": "PLANNER"}
)

graph.add_edge("CHAT", END)
graph.add_edge("PLANNER", "EXECUTOR")
graph.add_edge("EXECUTOR", "VALIDATOR")
graph.add_edge("VALIDATOR", "ERROR_HANDLER")

graph.add_conditional_edges(
    "ERROR_HANDLER",
    error_route,
    {
        "PLANNER": "PLANNER",
        "EXECUTOR": "EXECUTOR",
        END: END
    }
)

app = graph.compile()