import re

def validator(state: dict) -> dict:
    """
    Code-based validator.
    It NEVER fixes answers, only judges them.
    """

    state["error_type"] = "ERROR_NONE"

    user_input = state.get("input", "").strip()
    answer = state.get("answer", "").strip()

    # Simple math validation: 2+3, 2*3, 4/2
    match = re.fullmatch(r"(\d+)\s*([\+\-\*/])\s*(\d+)", user_input)
    if match:
        a, op, b = match.groups()
        a, b = int(a), int(b)

        try:
            if op == "+":
                correct = a + b
            elif op == "-":
                correct = a - b
            elif op == "*":
                correct = a * b
            elif op == "/":
                correct = a / b

            if str(correct) != answer:
                state["error_type"] = "ERROR_VALIDATION_FAILED"
                state["correct_answer"] = str(correct)

        except Exception:
            state["error_type"] = "ERROR_EXECUTION_FAILED"

    return state