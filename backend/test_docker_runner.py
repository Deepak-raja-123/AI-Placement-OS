import subprocess
import time
import uuid

container_name = f"test-runner-{uuid.uuid4().hex[:8]}"

command = [
    "docker",
    "run",
    "--rm",
    "--name",
    container_name,
    "--network",
    "none",
    "--memory",
    "64m",
    "--cpus",
    "0.5",
    "--pids-limit",
    "50",
    "--read-only",
    "--security-opt",
    "no-new-privileges",
    "--cap-drop",
    "ALL",
    "--tmpfs",
    "/tmp:rw,noexec,nosuid,size=16m",
    "ai-placement-code-runner:latest",
    "python",
    "-",
]

print("Starting Docker...")

start = time.perf_counter()

process = subprocess.Popen(
    command,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
)

stdout, stderr = process.communicate(
    input='print("Hello World")',
    timeout=5,
)

elapsed = time.perf_counter() - start

print("Exit code:", process.returncode)
print("STDOUT:", stdout)
print("STDERR:", stderr)
print("Time:", round(elapsed, 3), "seconds")