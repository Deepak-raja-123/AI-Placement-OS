from app.services.code_runner import run_python_code


# Test Python code
result = run_python_code('print("Hello World")')


# Display execution result
print("STATUS:", repr(result.status))
print("STDOUT:", repr(result.stdout))
print("STDERR:", repr(result.stderr))
print("EXIT:", repr(result.exit_code))
print("TIME:", repr(result.runtime_ms))