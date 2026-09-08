"""Debug script to test Adzuna location parameter and country codes."""

import httpx
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
app_id = os.getenv("ADZUNA_APP_ID")
app_key = os.getenv("ADZUNA_APP_KEY")

if not app_id or not app_key:
    print("ERROR: Adzuna credentials not found in .env")
    exit(1)

BASE_URL = "https://api.adzuna.com/v1/api"
TIMEOUT = 10

print("=" * 80)
print("ADZUNA LOCATION DEBUG TEST")
print("=" * 80)
print(f"Using App ID: {app_id}")
print(f"Using App Key: [REDACTED]")
print()

test_cases = [
    {
        "name": "Test A: Keyword only (python) - GB endpoint",
        "country": "gb",
        "params": {
            "what": "python",
        },
    },
    {
        "name": "Test B: Location only (Coimbatore) - GB endpoint",
        "country": "gb",
        "params": {
            "where": "Coimbatore",
        },
    },
    {
        "name": "Test C: Keyword + Location (python + Coimbatore) - GB endpoint",
        "country": "gb",
        "params": {
            "what": "python developer",
            "where": "Coimbatore",
        },
    },
    {
        "name": "Test D: Keyword only (python) - India endpoint",
        "country": "in",
        "params": {
            "what": "python",
        },
    },
    {
        "name": "Test E: Location only (Coimbatore) - India endpoint",
        "country": "in",
        "params": {
            "where": "Coimbatore",
        },
    },
    {
        "name": "Test F: Keyword + Location (python developer + Coimbatore) - India endpoint",
        "country": "in",
        "params": {
            "what": "python developer",
            "where": "Coimbatore",
        },
    },
    {
        "name": "Test G: Software Developer + Coimbatore - India endpoint",
        "country": "in",
        "params": {
            "what": "software developer",
            "where": "Coimbatore",
        },
    },
]

for test in test_cases:
    print()
    print("-" * 80)
    print(test["name"])
    print("-" * 80)

    params = test["params"].copy()
    params["app_id"] = app_id
    params["app_key"] = app_key
    params["results_per_page"] = 10

    endpoint = f"{BASE_URL}/jobs/{test['country']}/search"
    print(f"Endpoint: {endpoint}")
    print(f"Parameters: {test['params']}")

    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            response = client.get(endpoint, params=params)
            print(f"Status Code: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                count = data.get("count", 0)
                total_pages = data.get("pages", 1)
                results = data.get("results", [])
                print(f"Total Results: {count}")
                print(f"Total Pages: {total_pages}")
                print(f"Results in this page: {len(results)}")

                if results:
                    print("\nFirst 2 results:")
                    for i, job in enumerate(results[:2]):
                        print(f"\n  Job {i+1}:")
                        print(f"    Title: {job.get('title', 'N/A')}")
                        print(f"    Company: {job.get('company', {}).get('display_name', 'N/A') if isinstance(job.get('company'), dict) else job.get('company', 'N/A')}")
                        print(f"    Location: {job.get('location', {}).get('display_name', 'N/A') if isinstance(job.get('location'), dict) else job.get('location', 'N/A')}")
                        print(f"    Salary Min: {job.get('salary_min', 'N/A')}")
                        print(f"    Salary Max: {job.get('salary_max', 'N/A')}")
            else:
                print(f"Error Response: {response.text[:500]}")

    except httpx.TimeoutException:
        print("ERROR: Request timed out")
    except httpx.RequestError as e:
        print(f"ERROR: {str(e)}")
    except Exception as e:
        print(f"ERROR: {str(e)}")

print()
print("=" * 80)
print("DEBUG TEST COMPLETE")
print("=" * 80)
