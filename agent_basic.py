from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

# -------------------------
# LLM CONFIG
# -------------------------
llm = OllamaLLM(
    model="qwen2.5:3b",
    temperature=0
)

# -------------------------
# PLANNER AGENT
# -------------------------
planner = PromptTemplate.from_template("""
ROLE: PLANNER AGENT

RULES:
- Do NOT answer the question
- Do NOT chat
- ONLY return clear numbered steps
- Each step must contain a real action

FORMAT:
1. <action>
2. <action>

EXAMPLE:
Task: What is 12 * 7?
1. Identify the two numbers
2. Multiply 12 by 7
3. Return the result

TASK:
{input}
""") | llm

# -------------------------
# EXECUTOR AGENT
# -------------------------
executor = PromptTemplate.from_template("""
ROLE: EXECUTION AGENT

RULES:
- Follow the steps exactly
- Perform the actions
- Output ONLY the final answer
- No explanations, no questions

STEPS:
{steps}
""") | llm

# -------------------------
# VALIDATOR AGENT
# -------------------------
validator = PromptTemplate.from_template("""
ROLE: VALIDATION AGENT

TASK:
Check if the answer correctly solves the user question.

RULES:
- If correct → output ONLY: VALID
- If incorrect → output ONLY: INVALID

USER QUESTION:
{question}

ANSWER:
{answer}
""") | llm

# -------------------------
# ERROR HANDLER AGENT
# -------------------------
error_handler = PromptTemplate.from_template("""
ROLE: ERROR HANDLER

Explain this system error simply
and suggest what went wrong.

ERROR:
{error}
""") | llm

# -------------------------
# MASTER AGENT CONFIG
# -------------------------
MAX_RETRIES = 3

print("\n✅ Agentic System Started (type 'exit' to stop)\n")

# -------------------------
# TRIGGER (User Input)
# -------------------------
while True:
    user_input = input("User: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Goodbye 👋")
        break

    try:
        # -------------------------
        # RETRY LOOP
        # -------------------------
        for attempt in range(1, MAX_RETRIES + 1):
            print(f"\n--- Attempt {attempt} ---")

            # PLANNER
            steps = planner.invoke({"input": user_input}).strip()
            print("[Planner Steps]\n", steps)

            # EXECUTOR
            answer = executor.invoke({"steps": steps}).strip()
            print("[Executor Answer]\n", answer)

            # VALIDATOR
            validation = validator.invoke({
                "question": user_input,
                "answer": answer
            }).strip()
            print("[Validator]\n", validation)

            # APPROVER (rule-based)
            if validation == "VALID":
                print("\n✅ APPROVED FINAL ANSWER:", answer)
                break
            else:
                print("❌ Validation failed, retrying...")

        else:
            print("\n⚠️ Rejected after multiple failed attempts.")

    except Exception as e:
        # ERROR HANDLER (ONLY SYSTEM ERRORS)
        error_msg = error_handler.invoke({"error": str(e)})
        print("\n[System Error]\n", error_msg)