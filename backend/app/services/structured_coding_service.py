import asyncio
import base64
import contextlib
import io
import math
import json
from typing import Any

from app.services.code_runner import MAX_CODE_LENGTH, run_python_code


STRUCTURED_RESULT_MARKER = "__STRUCTURED_RESULT__:"
FLOAT_TOLERANCE = 1e-6


def _build_wrapper(student_code: str) -> str:
    encoded_code = base64.b64encode(student_code.encode("utf-8")).decode("ascii")
    return f'''import base64
import contextlib
import io
import json
import math
import sys

student_code = base64.b64decode({encoded_code!r}).decode("utf-8")
captured = io.StringIO()
envelope = {{"ok": False, "stdout": "", "result": None, "error_type": None, "error": None}}

def is_json_value(value):
    if value is None or isinstance(value, (str, bool, int)):
        return True
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, list):
        return all(is_json_value(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and is_json_value(item) for key, item in value.items())
    return False

try:
    namespace = {{"__name__": "__student__"}}
    with contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
        exec(compile(student_code, "<student>", "exec"), namespace, namespace)
    solve = namespace.get("solve")
    if not callable(solve):
        raise RuntimeError("A callable solve(**kwargs) function is required.")
    input_data = json.load(sys.stdin)
    if not isinstance(input_data, dict):
        raise TypeError("Structured test input must be a JSON object.")
    with contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
        result = solve(**input_data)
    if not is_json_value(result):
        raise TypeError("solve must return a JSON-compatible value.")
    json.dumps(result, allow_nan=False)
    envelope.update({{"ok": True, "result": result}})
except Exception as exc:
    envelope.update({{"error_type": type(exc).__name__, "error": str(exc)}})
finally:
    envelope["stdout"] = captured.getvalue()
    print({STRUCTURED_RESULT_MARKER!r} + json.dumps(envelope, separators=(",", ":")))
'''


def _values_equal(actual: Any, expected: Any) -> bool:
    if isinstance(actual, bool) or isinstance(expected, bool):
        return type(actual) is type(expected) and actual == expected
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return abs(float(actual) - float(expected)) <= FLOAT_TOLERANCE
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(
            _values_equal(left, right) for left, right in zip(actual, expected)
        )
    if isinstance(actual, dict) and isinstance(expected, dict):
        return (
            set(actual) == set(expected)
            and all(_values_equal(actual[key], expected[key]) for key in actual)
        )
    return type(actual) is type(expected) and actual == expected


class StructuredCodingService:
    @staticmethod
    def run_code(
        language: str,
        code: str,
        test_cases: list[dict[str, Any]],
    ) -> dict[str, Any]:
        if language != "python":
            return StructuredCodingService._error_result(
                "Unsupported Language", "Only Python is currently supported."
            )
        if not code or not code.strip():
            return StructuredCodingService._error_result("Runtime Error", "Code cannot be empty.")
        if len(code) > MAX_CODE_LENGTH:
            return StructuredCodingService._error_result("Runtime Error", "Code exceeds the maximum allowed length.")
        if not test_cases:
            return StructuredCodingService._error_result("Runtime Error", "No test cases are configured for this problem.")

        passed = 0
        total_runtime = 0.0
        last_stdout = None
        last_stderr = None
        wrapper = _build_wrapper(code)

        for test_case in test_cases:
            input_data = test_case.get("input") if isinstance(test_case, dict) else None
            expected = test_case.get("expected_output") if isinstance(test_case, dict) else None
            if not isinstance(input_data, dict):
                return StructuredCodingService._result("Runtime Error", passed, len(test_cases), total_runtime, None, "Structured input must be a JSON object.")

            result = run_python_code(
                code=wrapper,
                input_data=json.dumps(input_data, separators=(",", ":")),
            )
            total_runtime += result.runtime_ms
            envelope = None
            if result.status == "Success":
                marker_index = result.stdout.rfind(STRUCTURED_RESULT_MARKER)
                if marker_index >= 0:
                    try:
                        envelope = json.loads(result.stdout[marker_index + len(STRUCTURED_RESULT_MARKER):].strip())
                    except json.JSONDecodeError:
                        envelope = None

            if result.status != "Success":
                return StructuredCodingService._result(result.status, passed, len(test_cases), total_runtime, result.stdout or None, result.stderr or None)
            if not envelope or not envelope.get("ok"):
                error_type = (envelope or {}).get("error_type")
                status = "Syntax Error" if error_type == "SyntaxError" else "Runtime Error"
                return StructuredCodingService._result(status, passed, len(test_cases), total_runtime, (envelope or {}).get("stdout"), (envelope or {}).get("error") or "Structured execution failed.")

            last_stdout = envelope.get("stdout") or None
            if not _values_equal(envelope.get("result"), expected):
                return StructuredCodingService._result("Wrong Answer", passed, len(test_cases), total_runtime, last_stdout, "Returned value did not match the expected result.")
            passed += 1

        return StructuredCodingService._result("Accepted", passed, len(test_cases), total_runtime, last_stdout, last_stderr)

    @staticmethod
    async def run_code_async(language: str, code: str, test_cases: list[dict[str, Any]]) -> dict[str, Any]:
        return await asyncio.to_thread(StructuredCodingService.run_code, language, code, test_cases)

    @staticmethod
    def _result(status: str, passed: int, total: int, runtime: float, stdout: str | None, stderr: str | None) -> dict[str, Any]:
        return {
            "status": status,
            "stdout": stdout,
            "stderr": stderr,
            "runtime_ms": round(runtime, 2),
            "memory_mb": 0.0,
            "test_cases_passed": passed,
            "total_test_cases": total,
        }

    @staticmethod
    def _error_result(status: str, stderr: str) -> dict[str, Any]:
        return StructuredCodingService._result(status, 0, 0, 0.0, None, stderr)


structured_coding_service = StructuredCodingService()