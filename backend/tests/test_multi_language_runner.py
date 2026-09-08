"""
Automated tests for multi-language code execution.

Tests Python, C, C++, Java, and JavaScript execution via execute_code
and CodingService.
"""

import pytest
from app.services.code_runner import (
    execute_code,
    check_tool_availability,
    normalize_language,
)
from app.services.coding_service import coding_service


# ============================================================
# Phase 2 — Language Normalization Tests
# ============================================================

def test_language_normalization():
    assert normalize_language("Python") == "python"
    assert normalize_language("py") == "python"
    assert normalize_language("C") == "c"
    assert normalize_language("C++") == "cpp"
    assert normalize_language("cpp") == "cpp"
    assert normalize_language("Java") == "java"
    assert normalize_language("JavaScript") == "javascript"
    assert normalize_language("js") == "javascript"


# ============================================================
# Phase 18 — Basic Language Execution Tests (Input: 123 -> Output: 123)
# ============================================================

def test_execute_python_echo():
    code = 'print(input(), end="")'
    result = execute_code("python", code, input_data="123")
    assert result.status == "Success"
    assert result.stdout.strip() == "123"
    assert result.exit_code == 0


def test_execute_c_echo():
    code = """#include <stdio.h>
int main() {
    int x;
    if (scanf("%d", &x) == 1) {
        printf("%d", x);
    }
    return 0;
}"""
    result = execute_code("c", code, input_data="123")
    assert result.status == "Success"
    assert result.stdout.strip() == "123"
    assert result.exit_code == 0


def test_execute_cpp_echo():
    code = """#include <iostream>
using namespace std;
int main() {
    int x;
    cin >> x;
    cout << x;
    return 0;
}"""
    result = execute_code("cpp", code, input_data="123")
    assert result.status == "Success"
    assert result.stdout.strip() == "123"
    assert result.exit_code == 0


def test_execute_java_echo():
    code = """import java.util.*;
public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        if (sc.hasNextInt()) {
            int x = sc.nextInt();
            System.out.print(x);
        }
    }
}"""
    result = execute_code("java", code, input_data="123")
    assert result.status == "Success"
    assert result.stdout.strip() == "123"
    assert result.exit_code == 0


def test_execute_javascript_echo():
    code = """const fs = require("fs");
const input = fs.readFileSync(0, "utf8").trim();
process.stdout.write(input);"""
    result = execute_code("javascript", code, input_data="123")
    assert result.status == "Success"
    assert result.stdout.strip() == "123"
    assert result.exit_code == 0


# ============================================================
# Error Case Tests
# ============================================================

def test_compile_error():
    # C syntax error
    code = """#include <stdio.h>
int main() {
    printf("hello"
    return 0;
}"""
    result = execute_code("c", code, input_data="")
    assert result.status == "Compile Error"
    assert result.exit_code != 0
    assert result.stderr != ""


def test_runtime_error():
    # Python zero division
    code = "x = 1 / 0"
    result = execute_code("python", code, input_data="")
    assert result.status == "Runtime Error"
    assert result.exit_code != 0
    assert "ZeroDivisionError" in result.stderr


def test_timeout_infinite_loop():
    # C infinite loop
    code = """int main() {
    while(1);
    return 0;
}"""
    result = execute_code("c", code, input_data="")
    assert result.status == "Time Limit Exceeded"
    assert "time limit" in result.stderr.lower() or "timed out" in result.stderr.lower()


def test_empty_input():
    code = 'print("hello")'
    result = execute_code("python", code, input_data="")
    assert result.status == "Success"
    assert result.stdout.strip() == "hello"


def test_multiline_input():
    code = """import sys
lines = sys.stdin.read().split()
print(" ".join(lines))"""
    input_str = "hello\nworld\n123"
    result = execute_code("python", code, input_data=input_str)
    assert result.status == "Success"
    assert result.stdout.strip() == "hello world 123"


# ============================================================
# Phase 11 — Test Case Execution via CodingService
# ============================================================

def test_coding_service_cpp_multi_test_cases():
    code = """#include <iostream>
using namespace std;
int main() {
    int a, b;
    if (cin >> a >> b) {
        cout << a + b;
    }
    return 0;
}"""
    sample_tests = [
        {"input": "2 3\n", "expected_output": "5"},
        {"input": "10 20\n", "expected_output": "30"},
    ]
    hidden_tests = [
        {"input": "-1 1\n", "expected_output": "0"},
    ]
    res = coding_service.run_code("cpp", code, sample_tests, hidden_tests)
    assert res["status"] == "Accepted"
    assert res["test_cases_passed"] == 3
    assert res["total_test_cases"] == 3
