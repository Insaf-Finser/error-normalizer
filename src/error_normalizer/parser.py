import re
from pathlib import Path

from .detectors import detect_python_traceback
from .models import ErrorInfo, StackFrame


def parse_error(text: str) -> ErrorInfo:

    if not text.strip():
        raise ValueError("The error cannot be empty")

    if not detect_python_traceback(text):
        raise ValueError("Input is not a recognized Python traceback")

    pattern = r'^\s*File "(?P<filename>.+?)", line (?P<line_number>\d+), in (?P<function>.+)$'

    matches = re.finditer(pattern, text, re.MULTILINE)

    lines = text.splitlines()
    frames = []

    for match in matches:

        line_index = text.count("\n", 0, match.start())

        source_line = None
        if line_index + 1 < len(lines):
            candidate = lines[line_index + 1]
            if candidate[:1].isspace() and candidate.strip():
                source_line = candidate.strip()

        frame = StackFrame(
            filename=Path(match.group("filename")),
            line_number=int(match.group("line_number")),
            function=match.group("function"),
            source_line=source_line
        )

        frames.append(frame)
    if not frames:
        raise ValueError("No stack frames found in traceback")

    pattern = r"^(?P<error_type>[A-Za-z_][\w.]*)\s*:\s*(?P<message>.*)$"
    errors = re.findall(pattern,text,re.MULTILINE)
    if not errors:
        raise ValueError("Could not identify the exception")

    error_type, message = errors[-1]

    return ErrorInfo(
        error_type=error_type,
        message=message,
        language="python",
        frames=tuple(frames),
        raw = text
    )

if __name__ == "__main__":
    result = parse_error("""Traceback (most recent call last):
  File "main.py", line 10, in <module>
    connect()
  File "database.py", line 15, in connect
    db = 10 / 0
ZeroDivisionError: division by zero""")


    print(result.error_type)
    print(result.message)
    print(result.frames)
    print(result.raw)

    