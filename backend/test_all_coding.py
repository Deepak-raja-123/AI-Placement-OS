import asyncio

from app.services.coding_service import coding_service


async def main():

    code = '''
n = int(input())
print(n * n)
'''

    result = await coding_service.run_code_async(
        language="python",
        code=code,

        sample_test_cases=[
            {
                "input": "5",
                "expected_output": "25"
            },
            {
                "input": "10",
                "expected_output": "100"
            }
        ],

        hidden_test_cases=[
            {
                "input": "3",
                "expected_output": "9"
            },
            {
                "input": "7",
                "expected_output": "49"
            },
            {
                "input": "12",
                "expected_output": "144"
            }
        ]
    )

    print("RESULT:")
    print(result)


asyncio.run(main())
