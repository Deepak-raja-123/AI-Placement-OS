import json

import pytest

from app.services import structured_coding_service as structured_module
from app.services.coding_service import CodingService
from app.services.code_runner import ExecutionResult


def _install_runner(monkeypatch, envelopes):
    pending = list(envelopes)

    def fake_runner(code, input_data):
        envelope = pending.pop(0)
        runner_status = envelope.pop("runner_status", "Success")
        return ExecutionResult(
            status=runner_status,
            stdout=(
                structured_module.STRUCTURED_RESULT_MARKER
                + json.dumps(envelope)
            ),
            stderr="",
            exit_code=0 if runner_status == "Success" else -1,
            runtime_ms=2.5,
        )

    monkeypatch.setattr(structured_module, "run_python_code", fake_runner)


def test_structured_integer_return(monkeypatch):
    _install_runner(monkeypatch, [{"ok": True, "result": 7, "stdout": ""}])

    result = structured_module.structured_coding_service.run_code(
        "python",
        "def solve(**kwargs): return 7",
        [{"input": {"nums": [1, 2]}, "expected_output": 7}],
    )

    assert result["status"] == "Accepted"
    assert result["test_cases_passed"] == 1


def test_structured_array_input_and_return(monkeypatch):
    _install_runner(monkeypatch, [{"ok": True, "result": [1, 2, 3], "stdout": ""}])

    result = structured_module.structured_coding_service.run_code(
        "python",
        "def solve(**kwargs): return kwargs['nums']",
        [{"input": {"nums": [1, 2, 3]}, "expected_output": [1, 2, 3]}],
    )

    assert result["status"] == "Accepted"


def test_structured_multiple_parameters(monkeypatch):
    _install_runner(monkeypatch, [{"ok": True, "result": 15, "stdout": ""}])

    result = structured_module.structured_coding_service.run_code(
        "python",
        "def solve(**kwargs): return 15",
        [{"input": {"coins": [1, 2, 5], "amount": 11}, "expected_output": 15}],
    )

    assert result["status"] == "Accepted"


def test_structured_incorrect_answer(monkeypatch):
    _install_runner(monkeypatch, [{"ok": True, "result": 6, "stdout": ""}])

    result = structured_module.structured_coding_service.run_code(
        "python",
        "def solve(**kwargs): return 6",
        [{"input": {"value": 1}, "expected_output": 7}],
    )

    assert result["status"] == "Wrong Answer"
    assert result["test_cases_passed"] == 0


def test_structured_runtime_error(monkeypatch):
    _install_runner(monkeypatch, [{"ok": False, "error_type": "RuntimeError", "error": "boom", "stdout": ""}])

    result = structured_module.structured_coding_service.run_code(
        "python",
        "def solve(**kwargs): raise RuntimeError('boom')",
        [{"input": {}, "expected_output": 1}],
    )

    assert result["status"] == "Runtime Error"
    assert "boom" in result["stderr"]


def test_structured_missing_solve(monkeypatch):
    _install_runner(monkeypatch, [{"ok": False, "error_type": "RuntimeError", "error": "A callable solve(**kwargs) function is required.", "stdout": ""}])

    result = structured_module.structured_coding_service.run_code(
        "python",
        "answer = 1",
        [{"input": {}, "expected_output": 1}],
    )

    assert result["status"] == "Runtime Error"
    assert "solve" in result["stderr"]


def test_structured_invalid_return_is_rejected(monkeypatch):
    _install_runner(monkeypatch, [{"ok": False, "error_type": "TypeError", "error": "solve must return a JSON-compatible value.", "stdout": ""}])

    result = structured_module.structured_coding_service.run_code(
        "python",
        "def solve(**kwargs): return {1, 2}",
        [{"input": {}, "expected_output": [1, 2]}],
    )

    assert result["status"] == "Runtime Error"
    assert "JSON-compatible" in result["stderr"]


def test_structured_timeout(monkeypatch):
    _install_runner(monkeypatch, [{"runner_status": "Time Limit Exceeded", "ok": False, "stdout": ""}])

    result = structured_module.structured_coding_service.run_code(
        "python",
        "def solve(**kwargs): return 1",
        [{"input": {}, "expected_output": 1}],
    )

    assert result["status"] == "Time Limit Exceeded"


def test_structured_stdout_does_not_affect_return_value(monkeypatch):
    _install_runner(monkeypatch, [{"ok": True, "result": 7, "stdout": "debug\\n"}])

    result = structured_module.structured_coding_service.run_code(
        "python",
        "def solve(**kwargs): print('debug'); return 7",
        [{"input": {}, "expected_output": 7}],
    )

    assert result["status"] == "Accepted"
    assert result["stdout"] == "debug\\n"


def test_existing_standard_problem_still_uses_stdout(monkeypatch):
    def fake_execute(language, code, input_data):
        assert language == "python"
        assert input_data == "1 2\n"
        return ExecutionResult("Success", "3\n", "", 0, 1.0)

    monkeypatch.setattr("app.services.coding_service.execute_code", fake_execute)
    result = CodingService.run_code(
        "python",
        "print(sum(map(int, input().split())))",
        [{"input": "1 2", "expected_output": "3"}],
        [],
    )

    assert result["status"] == "Accepted"
    assert result["test_cases_passed"] == 1


def test_structured_and_standard_modes_can_coexist(monkeypatch):
    _install_runner(monkeypatch, [{"ok": True, "result": True, "stdout": ""}])
    structured_result = structured_module.structured_coding_service.run_code(
        "python",
        "def solve(**kwargs): return True",
        [{"input": {"value": 1}, "expected_output": True}],
    )

    def fake_execute(language, code, input_data):
        return ExecutionResult("Success", "ok\n", "", 0, 1.0)

    monkeypatch.setattr("app.services.coding_service.execute_code", fake_execute)
    standard_result = CodingService.run_code(
        "python",
        "print('ok')",
        [{"input": "value", "expected_output": "ok"}],
        [],
    )

    assert structured_result["status"] == "Accepted"
    assert standard_result["status"] == "Accepted"


def test_structured_wrapper_uses_fixed_solve_contract():
    wrapper = structured_module._build_wrapper("def solve(**kwargs): return 1")

    assert "solve = namespace.get(\"solve\")" in wrapper
    assert "solve(**input_data)" in wrapper
    assert "contextlib.redirect_stdout" in wrapper
