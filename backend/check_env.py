"""
Environment diagnostic script for AI Placement OS Code Execution.

Checks availability of compilers and runtimes on the backend system.
"""

import sys
import shutil


def check_tool(name: str, binary: str) -> str:
    if name == "Python":
        path = sys.executable or shutil.which("python3") or shutil.which("python")
    else:
        path = shutil.which(binary)
    return "available" if path else "unavailable"


def main():
    results = {
        "Python": check_tool("Python", "python"),
        "GCC": check_tool("GCC", "gcc"),
        "G++": check_tool("G++", "g++"),
        "Java": check_tool("Java", "java"),
        "Javac": check_tool("Javac", "javac"),
        "Node": check_tool("Node", "node"),
    }

    print("==================================================")
    print("AI PLACEMENT OS — ENVIRONMENT DIAGNOSTIC CHECK")
    print("==================================================")
    for tool, status in results.items():
        print(f"{tool:8s}: {status}")
    print("==================================================")


if __name__ == "__main__":
    main()
