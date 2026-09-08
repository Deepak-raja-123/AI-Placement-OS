from app.services.code_runner import run_python_code
import time

start = time.perf_counter()

result = run_python_code('print("Hello World")')

print("STATUS:", result.status)
print("STDOUT:", repr(result.stdout))
print("STDERR:", repr(result.stderr))
print("EXIT:", result.exit_code)
print("TIME:", round(time.perf_counter() - start, 3))