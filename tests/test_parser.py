
from pathlib import Path

import pytest

from error_normalizer import parse_error
from error_normalizer.detectors import detect_python_traceback
from error_normalizer.models import ErrorInfo, StackFrame

STANDARD_TRACEBACK = """Traceback (most recent call last):
  File "main.py", line 10, in <module>
    connect()
  File "database.py", line 15, in connect
    db = 10 / 0
ZeroDivisionError: division by zero"""

class TestDetector:
    def test_standard_traceback(self):
        text= """Traceback (most recent call last):
  File "main.py", line 10, in <module>
    connect()
  File "database.py", line 15, in connect
    db = 10 / 0
ZeroDivisionError: division by zero"""
        assert detect_python_traceback(text) == True

    def test_single_line_exception(self):
        text = """ZeroDivisionError: division by zero"""

        assert detect_python_traceback(text) == False

    def test_exception_without_traceback(self):
            text = """ValueError: Invalid configuration"""
    
            assert detect_python_traceback(text) == False

    def test_chained_traceback(self):
            text= """Traceback (most recent call last):
  File "main.py", line 5, in <module>
    connect()
ValueError: Invalid database URL

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "main.py", line 8, in <module>
    raise RuntimeError("Connection failed")
RuntimeError: Connection failed"""
            assert detect_python_traceback(text) == True

    def test_empty_string(self):
        text = ""

        assert detect_python_traceback(text) == False

    def test_random_text(self):
         text = "dhntyjtbgvcgbtgbvtbtvryvf gtvuyt rbyby mrrtrvvhdhb"

         assert detect_python_traceback(text) == False


class TestParser:
    def test_standard_traceback_returns_error_info(self):
        result = parse_error(STANDARD_TRACEBACK)

        assert result == ErrorInfo(
            error_type="ZeroDivisionError",
            message="division by zero",
            language="python",
            frames=(
                StackFrame(
                    filename=Path("main.py"),
                    line_number=10,
                    function="<module>",
                    source_line="connect()",
                ),
                StackFrame(
                    filename=Path("database.py"),
                    line_number=15,
                    function="connect",
                    source_line="db = 10 / 0",
                ),
            ),
            raw=STANDARD_TRACEBACK,
        )

    def test_multiple_stack_frames_are_extracted(self):
        result = parse_error(STANDARD_TRACEBACK)

        assert len(result.frames) == 2
        assert [frame.function for frame in result.frames] == [
            "<module>",
            "connect",
        ]

    @pytest.mark.parametrize("text", ["", " \n\t"])
    def test_empty_input_raises_value_error(self, text):
        with pytest.raises(ValueError):
            parse_error(text)

    def test_random_text_raises_value_error(self):
        with pytest.raises(ValueError):
            parse_error("This is not a traceback")

    def test_chained_traceback_selects_final_exception(self):
        text = """Traceback (most recent call last):
  File "main.py", line 5, in <module>
    connect()
ValueError: Invalid database URL

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "main.py", line 8, in <module>
    raise RuntimeError("Connection failed")
RuntimeError: Connection failed"""

        result = parse_error(text)

        assert result.error_type == "RuntimeError"
        assert result.message == "Connection failed"
        assert len(result.frames) == 2

    def test_missing_source_line_does_not_raise_index_error(self):
        text = """Traceback (most recent call last):
  File "main.py", line 10, in <module>"""

        with pytest.raises(ValueError, match="Could not identify the exception"):
            parse_error(text)

    def test_traceback_frame_without_source_code_line(self):
        text = """Traceback (most recent call last):
  File "main.py", line 10, in <module>
ZeroDivisionError: division by zero"""

        result = parse_error(text)

        assert result.frames[0].source_line is None

    def test_traceback_frame_with_ordinary_source_code_line(self):
        text = """Traceback (most recent call last):
  File "main.py", line 10, in <module>
    result = 10 / 0
ZeroDivisionError: division by zero"""

        result = parse_error(text)

        assert result.frames[0].source_line == "result = 10 / 0"

    def test_chained_traceback_does_not_treat_exception_summary_as_source_line(self):
        text = """Traceback (most recent call last):
  File "main.py", line 5, in <module>
ValueError: Invalid database URL

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "main.py", line 8, in <module>
    raise RuntimeError("Connection failed")
RuntimeError: Connection failed"""

        result = parse_error(text)

        assert result.frames[0].source_line is None