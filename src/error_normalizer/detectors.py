

def detect_python_traceback(text: str) -> bool:
    return (
        "Traceback (most recent call last):" in text
        or "Traceback (most recent call first):" in text
    )