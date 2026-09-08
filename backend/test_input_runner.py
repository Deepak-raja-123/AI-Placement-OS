from app.services.code_runner import run_python_code

code = '''
n = int(input())
print(n * n)
'''

result = run_python_code(
    code,
    "5\n"
)

print("STATUS:", repr(result.status))
print("STDOUT:", repr(result.stdout))
print("STDERR:", repr(result.stderr))
print("EXIT:", repr(result.exit_code))
print("TIME:", repr(result.runtime_ms))
