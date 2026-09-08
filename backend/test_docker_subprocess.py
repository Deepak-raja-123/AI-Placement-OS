import subprocess

code = 'print("Hello World")'

docker_command = [
    "docker",
    "run",
    "--rm",
    "-i",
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
    "ai-placement-code-runner:latest",
    "python",
    "-",
]

print("COMMAND:")
print(docker_command)

print("\nRUNNING...\n")

process = subprocess.Popen(
    docker_command,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    encoding="utf-8",
    errors="replace",
)

stdout, stderr = process.communicate(
    input=code,
    timeout=5,
)

print("RETURN CODE:", process.returncode)
print("STDOUT:", repr(stdout))
print("STDERR:", repr(stderr))
