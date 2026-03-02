from typing import TypedDict, Literal
import re

from langgraph.graph import StateGraph, END
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

# =========================================================
# STATE
# =========================================================
class AgentState(TypedDict):
    user_input: str
    route: Literal["CHAT", "TASK"]
    steps: str
    answer: str
    validation: Literal["VALID", "INVALID"]
    retries: int

# =========================================================
# LLM (DETERMINISTIC)
# =========================================================
llm = OllamaLLM(model="qwen2.5:3b", temperature=0)

# =========================================================
# PROMPTS
# =========================================================
router_prompt = PromptTemplate.from_template("""
ROLE: ROUTER
Classify the input.

Rules:
- CHAT → greetings, casual talk, opinions
- TASK → math, reasoning, problem solving

Output ONLY one word: CHAT or TASK

INPUT:
{input}
""")

chat_prompt = PromptTemplate.from_template("""
ROLE: CHAT AGENT
Reply politely and briefly.

USER:
{input}
""")

planner_prompt = PromptTemplate.from_template("""
ROLE: PLANNER AGENT

STRICT RULES:
- Do NOT answer the question
- Do NOT explain
- ONLY numbered steps
- Each step must contain a concrete action

FORMAT:
1. <action>
2. <action>
3. <action>

EXAMPLE:
Question: 3 * 9
1. Identify the numbers 3 and 9
2. Multiply 3 by 9
3. Return the result

QUESTION:
{input}
""")

executor_prompt = PromptTemplate.from_template("""
ROLE: EXECUTOR AGENT

RULES:
- Execute the steps internally
- Output ONLY the final answer
- No explanations
- No markdown

STEPS:
{steps}
""")

# LLM validator is fallback only
validator_prompt = PromptTemplate.from_template("""
ROLE: VALIDATOR

Output ONLY:
VALID or INVALID

QUESTION:
{question}

ANSWER:
{answer}
""")

# =========================================================
# NODES
# =========================================================
def router_node(state: AgentState):
    route = (router_prompt | llm).invoke(
        {"input": state["user_input"]}
    ).strip().upper()
    return {**state, "route": route}

def chat_node(state: AgentState):
    response = (chat_prompt | llm).invoke(
        {"input": state["user_input"]}
    )
    print("\n💬 Chat:", response)
    return state

def planner_node(state: AgentState):
    steps = (planner_prompt | llm).invoke(
        {"input": state["user_input"]}
    )
    print("\n[Planner]\n", steps)
    return {**state, "steps": steps}

def executor_node(state: AgentState):
    answer = (executor_prompt | llm).invoke(
        {"steps": state["steps"]}
    ).strip()
    print("\n[Executor]\n", answer)
    return {**state, "answer": answer}

# =========================================================
# DETERMINISTIC VALIDATOR (CORRECT WAY)
# =========================================================
def validator_node(state: AgentState):
    question = state["user_input"].strip()
    answer = state["answer"].strip()

    try:
        # Simple arithmetic validation
        match = re.match(
            r"^\s*(\d+)\s*([\+\-\*/])\s*(\d+)\s*$",
            question
        )

        if match:
            a, op, b = match.groups()
            a, b = int(a), int(b)

            if op == "+":
                correct = a + b
            elif op == "-":
                correct = a - b
            elif op == "*":
                correct = a * b
            elif op == "/":
                correct = a / b

            validation = "VALID" if str(correct) == answer else "INVALID"

        else:
            # Non-math → fallback to LLM validator
            validation = (validator_prompt | llm).invoke({
                "question": question,
                "answer": answer
            }).strip().upper()

    except Exception:
        validation = "INVALID"

    print("\n[Validator]\n", validation)
    return {**state, "validation": validation}

def retry_node(state: AgentState):
    retries = state["retries"] + 1
    print(f"\n🔁 Retrying... ({retries})")
    return {**state, "retries": retries}

def approver_node(state: AgentState):
    print("\n✅ APPROVED FINAL ANSWER:", state["answer"])
    return state

# =========================================================
# DECISIONS
# =========================================================
def route_decision(state: AgentState):
    return state["route"]

def validation_decision(state: AgentState):
    if state["validation"] == "VALID":
        return "APPROVE"
    if state["retries"] >= 2:
        return "END"
    return "RETRY"

# =========================================================
# GRAPH
# =========================================================
graph = StateGraph(AgentState)

graph.add_node("ROUTER", router_node)
graph.add_node("CHAT", chat_node)
graph.add_node("PLANNER", planner_node)
graph.add_node("EXECUTOR", executor_node)
graph.add_node("VALIDATOR", validator_node)
graph.add_node("RETRY", retry_node)
graph.add_node("APPROVER", approver_node)

graph.set_entry_point("ROUTER")

graph.add_conditional_edges(
    "ROUTER",
    route_decision,
    {
        "CHAT": "CHAT",
        "TASK": "PLANNER"
    }
)

graph.add_edge("CHAT", END)
graph.add_edge("PLANNER", "EXECUTOR")
graph.add_edge("EXECUTOR", "VALIDATOR")

graph.add_conditional_edges(
    "VALIDATOR",
    validation_decision,
    {
        "APPROVE": "APPROVER",
        "RETRY": "RETRY",
        "END": END
    }
)

graph.add_edge("RETRY", "PLANNER")
graph.add_edge("APPROVER", END)

app = graph.compile()

# =========================================================
# TRIGGER (USER LOOP)
# =========================================================
print("\n🚀 LangGraph Agent Started (type 'exit' to stop)\n")

while True:
    user_input = input("User: ")
    if user_input.lower() in ["exit", "quit"]:
        break

    app.invoke({
        "user_input": user_input,
        "retries": 0
    })