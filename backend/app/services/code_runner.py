"""
Multi-language code execution service.

Supports:
- Python
- C
- C++
- Java
- JavaScript

Each execution runs inside an isolated temporary directory with:
- System runtime/compiler availability verification
- Argument array subprocess execution (no shell=True)
- Execution timeouts
- Output and input size limits
- Stdin test input piping
- Java public class resolution
- Automatic directory cleanup
"""

import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple


# ============================================================
# Configuration
# ============================================================

EXECUTION_TIMEOUT_SECONDS = 10

MAX_OUTPUT_BYTES = 65_536       # 64 KB per stream
MAX_CODE_LENGTH = 8_000         # characters
MAX_INPUT_LENGTH = 65_536       # 64 KB

SUPPORTED_LANGUAGES = {"python", "c", "cpp", "java", "javascript"}

LANGUAGE_ALIASES = {
    "python": "python",
    "py": "python",
    "c": "c",
    "cpp": "cpp",
    "c++": "cpp",
    "java": "java",
    "javascript": "javascript",
    "js": "javascript",
}


# ============================================================
# Result
# ============================================================

@dataclass
class ExecutionResult:
    status: str
    stdout: str
    stderr: str
    exit_code: int
    runtime_ms: float


# ============================================================
# Language Normalization & Tool Availability
# ============================================================

def normalize_language(lang: str) -> str:
    """
    Normalize language string to canonical identifier.
    """
    if not lang:
        return ""
    normalized = lang.strip().lower()
    return LANGUAGE_ALIASES.get(normalized, normalized)


def get_tool_command(tool: str) -> Optional[str]:
    """
    Find binary path for system commands or runtimes.
    """
    if tool in ("python", "python3"):
        return sys.executable or shutil.which("python3") or shutil.which("python")
    return shutil.which(tool)


def check_tool_availability(language: str) -> Tuple[bool, str]:
    """
    Verify if required compilers/runtimes for the normalized language exist on backend.
    """
    norm_lang = normalize_language(language)

    if norm_lang == "python":
        py = get_tool_command("python")
        if not py:
            return False, "Python execution is unavailable because Python is not installed on the backend."
        return True, ""

    elif norm_lang == "c":
        gcc = get_tool_command("gcc")
        if not gcc:
            return False, "C execution is unavailable because gcc is not installed on the backend."
        return True, ""

    elif norm_lang == "cpp":
        gpp = get_tool_command("g++")
        if not gpp:
            return False, "C++ execution is unavailable because g++ is not installed on the backend."
        return True, ""

    elif norm_lang == "java":
        javac = get_tool_command("javac")
        java = get_tool_command("java")
        if not javac or not java:
            return False, "Java execution is unavailable because javac/java is not installed on the backend."
        return True, ""

    elif norm_lang == "javascript":
        node = get_tool_command("node")
        if not node:
            return False, "JavaScript execution is unavailable because Node.js is not installed on the backend."
        return True, ""

    return False, f"Language '{language}' is not supported."


# ============================================================
# Helpers
# ============================================================

def _sanitize_error(message: str) -> str:
    """
    Remove internal filesystem paths from error messages.
    """
    if not message:
        return ""

    sanitized = message

    # Replace absolute path to execution temp dir or files with relative basename
    sanitized = re.sub(r"[A-Za-z]:\\[^\s\"']*\\executions\\[a-f0-9]+\\", "", sanitized)
    sanitized = re.sub(r"/(?:tmp|var/folders)/[^\s\"']*/executions/[a-f0-9]+/", "", sanitized)

    # Generic Windows/Unix path strip for source file names
    sanitized = re.sub(r"[A-Za-z]:\\[^\s\"']+\\([^\s\"'\\]+\.(?:c|cpp|java|js|py|exe|class))", r"\1", sanitized)
    sanitized = re.sub(r"/(?:[^\s\"']+/)+([^\s\"'/]+\.(?:c|cpp|java|js|py|exe|class))", r"\1", sanitized)

    return sanitized.strip()


def _truncate(text: str, max_bytes: int) -> str:
    """
    Prevent huge stdout/stderr responses.
    """
    if not text:
        return ""

    encoded = text.encode("utf-8", errors="replace")
    if len(encoded) <= max_bytes:
        return text

    truncated = encoded[:max_bytes].decode("utf-8", errors="replace")
    return truncated + "\n[Output truncated]"


# ============================================================
# Temporary Directory Execution Engine
# ============================================================

def run_code_in_temp_dir(
    language: str,
    code: str,
    input_data: str = "",
) -> ExecutionResult:
    """
    Execute code inside an isolated temporary directory.
    """
    norm_lang = normalize_language(language)

    # 1. Check compiler / runtime tool availability
    available, err_msg = check_tool_availability(norm_lang)
    if not available:
        return ExecutionResult(
            status="Runtime Error",
            stdout="",
            stderr=err_msg,
            exit_code=-1,
            runtime_ms=0.0,
        )

    # 2. Provision isolated directory
    base_temp_dir = Path(__file__).resolve().parents[2] / "temp" / "executions"
    base_temp_dir.mkdir(parents=True, exist_ok=True)

    unique_id = uuid.uuid4().hex
    execution_dir = base_temp_dir / unique_id
    execution_dir.mkdir(parents=True, exist_ok=True)

    try:
        is_windows = os.name == "nt"
        exe_ext = ".exe" if is_windows else ""

        compile_cmd = None

        if norm_lang == "python":
            file_path = execution_dir / "main.py"
            file_path.write_text(code, encoding="utf-8")
            run_cmd = [get_tool_command("python"), "main.py"]

        elif norm_lang == "c":
            file_path = execution_dir / "main.c"
            file_path.write_text(code, encoding="utf-8")
            exe_name = f"main{exe_ext}"
            compile_cmd = [get_tool_command("gcc"), "main.c", "-o", exe_name, "-O2", "-static"]
            run_cmd = [str(execution_dir / exe_name)]

        elif norm_lang == "cpp":
            file_path = execution_dir / "main.cpp"
            file_path.write_text(code, encoding="utf-8")
            exe_name = f"main{exe_ext}"
            compile_cmd = [get_tool_command("g++"), "main.cpp", "-o", exe_name, "-O2", "-static"]
            run_cmd = [str(execution_dir / exe_name)]

        elif norm_lang == "java":
            # Detect public class name if provided
            match = re.search(r"public\s+class\s+([A-Za-z_][A-Za-z0-9_]*)", code)
            class_name = match.group(1) if match else "Main"
            file_path = execution_dir / f"{class_name}.java"
            file_path.write_text(code, encoding="utf-8")
            compile_cmd = [get_tool_command("javac"), "-encoding", "UTF-8", f"{class_name}.java"]
            run_cmd = [get_tool_command("java"), "-cp", ".", class_name]

        elif norm_lang == "javascript":
            file_path = execution_dir / "main.js"
            file_path.write_text(code, encoding="utf-8")
            run_cmd = [get_tool_command("node"), "main.js"]

        else:
            return ExecutionResult(
                status="Unsupported Language",
                stdout="",
                stderr=f"Language '{language}' is not supported.",
                exit_code=-1,
                runtime_ms=0.0,
            )

        # 3. Compilation phase if required
        if compile_cmd:
            comp_start = time.perf_counter()
            try:
                comp_proc = subprocess.Popen(
                    compile_cmd,
                    cwd=str(execution_dir),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                )
                comp_out, comp_err = comp_proc.communicate(timeout=EXECUTION_TIMEOUT_SECONDS)
            except subprocess.TimeoutExpired:
                try:
                    comp_proc.kill()
                except Exception:
                    pass
                return ExecutionResult(
                    status="Time Limit Exceeded",
                    stdout="",
                    stderr="Compilation timed out.",
                    exit_code=-1,
                    runtime_ms=round((time.perf_counter() - comp_start) * 1000, 2),
                )
            except Exception as e:
                return ExecutionResult(
                    status="Compile Error",
                    stdout="",
                    stderr=_sanitize_error(str(e)),
                    exit_code=-1,
                    runtime_ms=round((time.perf_counter() - comp_start) * 1000, 2),
                )

            if comp_proc.returncode != 0:
                return ExecutionResult(
                    status="Compile Error",
                    stdout=_truncate(comp_out or "", MAX_OUTPUT_BYTES),
                    stderr=_sanitize_error(_truncate(comp_err or "", MAX_OUTPUT_BYTES)),
                    exit_code=comp_proc.returncode,
                    runtime_ms=round((time.perf_counter() - comp_start) * 1000, 2),
                )

        # 4. Execution phase
        start = time.perf_counter()
        proc = subprocess.Popen(
            run_cmd,
            cwd=str(execution_dir),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        try:
            stdout, stderr = proc.communicate(
                input=input_data,
                timeout=EXECUTION_TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired:
            try:
                proc.kill()
            except Exception:
                pass
            elapsed = time.perf_counter() - start
            return ExecutionResult(
                status="Time Limit Exceeded",
                stdout="",
                stderr=f"Execution exceeded {EXECUTION_TIMEOUT_SECONDS} second time limit.",
                exit_code=-1,
                runtime_ms=round(elapsed * 1000, 2),
            )

        elapsed = time.perf_counter() - start
        stdout = stdout or ""
        stderr = stderr or ""

        # Enforce memory/output limits
        if len(stdout.encode("utf-8", errors="replace")) > MAX_OUTPUT_BYTES:
            return ExecutionResult(
                status="Runtime Error",
                stdout=_truncate(stdout, MAX_OUTPUT_BYTES),
                stderr="Output limit exceeded.",
                exit_code=-1,
                runtime_ms=round(elapsed * 1000, 2),
            )

        stdout = _truncate(stdout, MAX_OUTPUT_BYTES)
        stderr = _truncate(stderr, MAX_OUTPUT_BYTES)
        stderr = _sanitize_error(stderr)
        exit_code = proc.returncode

        if exit_code == 0:
            status = "Success"
        elif "SyntaxError" in stderr or "syntax error" in stderr.lower():
            status = "Syntax Error"
        else:
            status = "Runtime Error"

        return ExecutionResult(
            status=status,
            stdout=stdout,
            stderr=stderr,
            exit_code=exit_code,
            runtime_ms=round(elapsed * 1000, 2),
        )

    except Exception as exc:
        return ExecutionResult(
            status="Runtime Error",
            stdout="",
            stderr=_sanitize_error(f"Execution error: {str(exc)}"),
            exit_code=-1,
            runtime_ms=0.0,
        )

    finally:
        # Clean up temporary directory
        shutil.rmtree(execution_dir, ignore_errors=True)


# ============================================================
# Backward-compatible Python runner
# ============================================================

def run_python_code(
    code: str,
    input_data: str = "",
) -> ExecutionResult:
    """
    Execute Python code inside an isolated execution directory.
    """
    return execute_code("python", code, input_data)


# ============================================================
# Main Public Entry Point
# ============================================================

def execute_code(
    language: str,
    code: str,
    input_data: str = "",
) -> ExecutionResult:
    """
    Execute user-submitted code for Python, C, C++, Java, or JavaScript.
    """
    norm_lang = normalize_language(language)

    if norm_lang not in SUPPORTED_LANGUAGES:
        return ExecutionResult(
            status="Unsupported Language",
            stdout="",
            stderr=(
                f"Language '{language}' is not supported. "
                f"Supported languages: {sorted(SUPPORTED_LANGUAGES)}"
            ),
            exit_code=-1,
            runtime_ms=0.0,
        )

    if not code or not code.strip():
        return ExecutionResult(
            status="Runtime Error",
            stdout="",
            stderr="Code cannot be empty.",
            exit_code=-1,
            runtime_ms=0.0,
        )

    if len(code) > MAX_CODE_LENGTH:
        return ExecutionResult(
            status="Runtime Error",
            stdout="",
            stderr=f"Code exceeds the maximum allowed length of {MAX_CODE_LENGTH} characters.",
            exit_code=-1,
            runtime_ms=0.0,
        )

    if len(input_data) > MAX_INPUT_LENGTH:
        return ExecutionResult(
            status="Runtime Error",
            stdout="",
            stderr=f"Input exceeds the maximum allowed length of {MAX_INPUT_LENGTH} characters.",
            exit_code=-1,
            runtime_ms=0.0,
        )

    return run_code_in_temp_dir(norm_lang, code, input_data)