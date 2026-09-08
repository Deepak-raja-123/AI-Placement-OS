# app/services/coding_service.py

import asyncio
from typing import Any, Dict, List

from app.services.code_runner import execute_code


class CodingService:
    """
    Service responsible for executing coding submissions
    against sample and hidden test cases.
    """

    # ========================================================
    # Normalize output
    # ========================================================

    @staticmethod
    def _normalize_output(output: str) -> str:
        """
        Normalize program output before comparison.

        Example:
            "25\n" == "25"
        """

        if output is None:
            return ""

        return output.strip()

    # ========================================================
    # Run one test case
    # ========================================================

    @staticmethod
    def _run_single_test(
        language: str,
        code: str,
        test_case: Dict[str, Any],
    ):
        """
        Execute the submitted code against one test case.
        """

        # Get input from database
        test_input = str(
            test_case.get("input", "")
        )

        # ----------------------------------------------------
        # IMPORTANT:
        # input() expects a line ending.
        # ----------------------------------------------------

        if not test_input.endswith("\n"):
            test_input += "\n"

        # Get expected output
        expected_output = str(
            test_case.get(
                "expected_output",
                "",
            )
        )

        # ----------------------------------------------------
        # Execute inside Docker sandbox
        # ----------------------------------------------------

        result = execute_code(
            language=language,
            code=code,
            input_data=test_input,
        )

        return result, expected_output

    # ========================================================
    # Run all test cases
    # ========================================================

    @staticmethod
    def run_code(
        language: str,
        code: str,
        sample_test_cases: List[Dict[str, Any]],
        hidden_test_cases: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Execute code against all sample and hidden tests.

        Possible statuses:

            Accepted
            Wrong Answer
            Runtime Error
            Syntax Error
            Time Limit Exceeded
            Unsupported Language
        """

        # ----------------------------------------------------
        # Combine sample + hidden test cases
        # ----------------------------------------------------

        test_cases = (
            list(sample_test_cases or [])
            + list(hidden_test_cases or [])
        )

        total_test_cases = len(test_cases)

        # ----------------------------------------------------
        # No test cases
        # ----------------------------------------------------

        if total_test_cases == 0:

            return {
                "status": "Runtime Error",
                "runtime_ms": 0.0,
                "memory_mb": 0.0,
                "test_cases_passed": 0,
                "total_test_cases": 0,
                "stdout": None,
                "stderr": (
                    "No test cases are configured "
                    "for this problem."
                ),
            }

        # ----------------------------------------------------
        # Counters
        # ----------------------------------------------------

        passed = 0
        total_runtime = 0.0

        last_stdout = ""
        last_stderr = ""

        # ====================================================
        # Execute each test case
        # ====================================================

        for test_case in test_cases:

            result, expected_output = (
                CodingService._run_single_test(
                    language=language,
                    code=code,
                    test_case=test_case,
                )
            )

            # ------------------------------------------------
            # Runtime
            # ------------------------------------------------

            total_runtime += result.runtime_ms

            last_stdout = result.stdout or ""

            last_stderr = result.stderr or ""

            # ------------------------------------------------
            # Check execution status
            # ------------------------------------------------

            if result.status != "Success":

                return {
                    "status": result.status,

                    "runtime_ms": round(
                        total_runtime,
                        2,
                    ),

                    "memory_mb": 0.0,

                    "test_cases_passed": passed,

                    "total_test_cases": total_test_cases,

                    "stdout": (
                        last_stdout
                        if last_stdout
                        else None
                    ),

                    "stderr": (
                        last_stderr
                        if last_stderr
                        else None
                    ),
                }

            # ------------------------------------------------
            # Normalize actual output
            # ------------------------------------------------

            actual_output = (
                CodingService._normalize_output(
                    result.stdout or ""
                )
            )

            # ------------------------------------------------
            # Normalize expected output
            # ------------------------------------------------

            expected_output = (
                CodingService._normalize_output(
                    expected_output
                )
            )

            # ------------------------------------------------
            # Compare
            # ------------------------------------------------

            if actual_output != expected_output:

                return {
                    "status": "Wrong Answer",

                    "runtime_ms": round(
                        total_runtime,
                        2,
                    ),

                    "memory_mb": 0.0,

                    "test_cases_passed": passed,

                    "total_test_cases": total_test_cases,

                    "stdout": (
                        last_stdout
                        if last_stdout
                        else None
                    ),

                    # Don't expose hidden test input/output.
                    "stderr": (
                        "Output did not match "
                        "the expected result."
                    ),
                }

            # ------------------------------------------------
            # Test passed
            # ------------------------------------------------

            passed += 1

        # ====================================================
        # All tests passed
        # ====================================================

        return {
            "status": "Accepted",

            "runtime_ms": round(
                total_runtime,
                2,
            ),

            "memory_mb": 0.0,

            "test_cases_passed": passed,

            "total_test_cases": total_test_cases,

            "stdout": (
                last_stdout
                if last_stdout
                else None
            ),

            "stderr": None,
        }

    # ========================================================
    # Async execution
    # ========================================================

    @staticmethod
    async def run_code_async(
        language: str,
        code: str,
        sample_test_cases: List[Dict[str, Any]],
        hidden_test_cases: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Run the blocking Docker execution in a worker thread.

        This keeps FastAPI's async event loop responsive.
        """

        return await asyncio.to_thread(
            CodingService.run_code,
            language,
            code,
            sample_test_cases,
            hidden_test_cases,
        )

    # ========================================================
    # AI Code Review
    # ========================================================

    @staticmethod
    def review_code(
        code: str,
        language: str,
    ) -> Dict[str, Any]:
        """
        Temporary code-review response.

        Gemini integration can be connected later.
        """

        return {
            "score": 88,

            "time_complexity": "O(N)",

            "space_complexity": "O(1)",

            "suggestions": [
                (
                    "Good use of HashMap "
                    "for fast lookups."
                ),
                (
                    "Consider handling "
                    "null/empty array "
                    "boundary conditions."
                ),
            ],

            "refactored_code": None,
        }


# ============================================================
# Service instance
# ============================================================

coding_service = CodingService()