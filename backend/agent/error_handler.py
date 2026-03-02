MAX_RETRIES = 2

def error_handler(state: dict) -> dict:
    error = state.get("error_type", "ERROR_NONE")
    retries = state.get("retry_count", 0)

    # ✅ No error → finish
    if error == "ERROR_NONE":
        return {
            **state,
            "next": "END"
        }

    if error == "ERROR_INVALID_INPUT":
        return {
            **state,
            "final_answer": "Your input looks incomplete or invalid.",
            "next": "END"
        }

    if retries >= MAX_RETRIES:
        return {
            **state,
            "final_answer": "I couldn’t complete this reliably. Please try again.",
            "next": "END"
        }

    if error == "ERROR_VALIDATION_FAILED":
        return {
            **state,
            "retry_count": retries + 1,
            "next": "EXECUTOR"
        }

    if error == "ERROR_EXECUTION_FAILED":
        return {
            **state,
            "retry_count": retries + 1,
            "next": "PLANNER"
        }

    return {
        **state,
        "final_answer": "Unexpected error.",
        "next": "END"
    }