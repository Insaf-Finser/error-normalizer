from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class StackFrame:
    filename: Path
    line_number: int
    function: str 
    source_line: str | None = None

@dataclass(frozen=True)
class ErrorInfo:
    error_type: str
    message: str
    language: str
    frames: tuple[StackFrame, ...]
    raw:str