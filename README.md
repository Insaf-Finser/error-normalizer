# error-normalizer

A lightweight Python traceback parser that converts raw Python tracebacks into structured, machine-readable error information.

## Overview

`error-normalizer` extracts useful information from Python tracebacks and organizes it into predictable data structures.

Instead of manually processing traceback strings, developers can retrieve:

- Exception type
- Exception message
- Source filenames
- Line numbers
- Function names
- Source-code lines (when available)
- Original traceback

The package is deterministic, lightweight, and runs entirely locally.

## Features

- Parse standard Python tracebacks.
- Extract multiple stack frames.
- Extract exception types and messages.
- Handle chained exceptions by selecting the final exception summary.
- Preserve the original traceback.
- Return structured, immutable data models.
- No AI, API keys, network requests, or external runtime dependencies.

## Installation

```bash
pip install error-normalizer
```

## Quick Start

```python
from error_normalizer import parse_error

traceback_text = """Traceback (most recent call last):
  File "main.py", line 10, in <module>
    connect()
  File "database.py", line 15, in connect
    db = 10 / 0
ZeroDivisionError: division by zero"""

error = parse_error(traceback_text)

print(error.error_type)
# ZeroDivisionError

print(error.message)
# division by zero

for frame in error.frames:
    print(frame.filename)
    print(frame.line_number)
    print(frame.function)
    print(frame.source_line)
```

## Data Models

### ErrorInfo

Represents a normalized error.

| Attribute | Type | Description |
|---|---|---|
| `error_type` | `str` | Exception class name |
| `message` | `str` | Exception message |
| `language` | `str` | Programming language (`python`) |
| `frames` | `tuple[StackFrame, ...]` | Extracted stack frames |
| `raw` | `str` | Original traceback |

### StackFrame

Represents an individual traceback frame.

| Attribute | Type | Description |
|---|---|---|
| `filename` | `Path` | Source filename |
| `line_number` | `int` | Line number |
| `function` | `str` | Function name |
| `source_line` | `str \| None` | Source code when available |

## API Reference

### `parse_error(text: str) -> ErrorInfo`

Parses a Python traceback and returns an `ErrorInfo` instance.

**Arguments**

- `text`: Raw Python traceback string.

**Returns**

An `ErrorInfo` object containing the extracted exception and stack-frame information.

**Raises**

- `ValueError`: When the input is empty, is not recognized as a Python traceback, contains no stack frames, or has no identifiable exception summary.

## Supported Input

The initial release focuses on standard Python traceback formats, including chained exceptions.

The parser is designed for completed traceback text rather than live exception objects.

## Limitations

- Python only in the initial release.
- Does not execute or debug source code.
- Does not retrieve source files from disk.
- Source lines are extracted from the traceback when available.
- Chained exceptions are represented using the final exception summary, while frames from the traceback sections are retained.
- Unusual traceback formats and some specialized exception displays may not be fully supported.

## Development

Clone the repository:

```bash
git clone https://github.com/Insaf-Finser/error-normalizer.git
cd error-normalizer
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install development dependencies:

```bash
python -m pip install pytest
python -m pip install -e .
```

Run tests:

```bash
python -m pytest -v
```

## Project Structure

```text
error-normalizer/
├── src/
│   └── error_normalizer/
│       ├── __init__.py
│       ├── detectors.py
│       ├── models.py
│       └── parser.py
├── tests/
│   └── test_parser.py
├── .gitignore
├── LICENSE
├── README.md
└── pyproject.toml
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.