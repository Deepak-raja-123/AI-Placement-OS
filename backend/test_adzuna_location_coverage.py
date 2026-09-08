"""
Adzuna Location Coverage Diagnostic Test

Tests 10 different location queries to determine:
1. If Adzuna supports smaller cities
2. If location format (city vs city, state) matters
3. Where the results are being lost in our pipeline

NEVER logs credentials.
"""

import httpx
import json
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()
app_id = os.getenv("ADZUNA_APP_ID")
app_key = os.getenv("ADZUNA_APP_KEY")

if not app_id or not app_key:
    print("❌ ERROR: Adzuna credentials not found in .env")
    exit(1)

BASE_URL = "https://api.adzuna.com/v1/api"
TIMEOUT = 15
COUNTRY = "in"

# Test cases: city name variations
test_cases = [
    ("Dindigul", "Dindigul only"),
    ("Dindigul, Tamil Nadu", "Dindigul with state"),
    ("Tenkasi", "Tenkasi only"),
    ("Tenkasi, Tamil Nadu", "Tenkasi with state"),
    ("Coimbatore", "Coimbatore only"),
    ("Coimbatore, Tamil Nadu", "Coimbatore with state"),
    ("Madurai", "Madurai only"),
    ("Madurai, Tamil Nadu", "Madurai with state"),
    ("Tiruchirappalli", "Tiruchirappalli only"),
    ("Tiruchirappalli, Tamil Nadu", "Tiruchirappalli with state"),
]

print("=" * 90)
print("ADZUNA LOCATION COVERAGE DIAGNOSTIC TEST")
print("=" * 90)
print(f"Timestamp: {datetime.now().isoformat()}")
print(f"Country: {COUNTRY}")
print(f"Endpoint: {BASE_URL}/jobs/{COUNTRY}/search")
print()

# Store results for comparison
results = []

for location, description in test_cases:
    print()
    print("-" * 90)
    print(f"TEST: {description}")
    print("-" * 90)
    print(f"Location Query: {location}")

    params = {
        "where": location,
        "results_per_page": 10,
        "app_id": app_id,
        "app_key": app_key,
    }

    endpoint = f"{BASE_URL}/jobs/{COUNTRY}/search"

    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            response = client.get(endpoint, params=params)
            print(f"HTTP Status: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                count = data.get("count", 0)
                pages = data.get("pages", 1)
                results_list = data.get("results", [])

                print(f"Total Jobs Found: {count}")
                print(f"Total Pages: {pages}")
                print(f"Results in this page: {len(results_list)}")

                # Extract first 3 job details
                job_titles = []
                job_locations = []
                if results_list:
                    print("\n  First 3 Jobs:")
                    for i, job in enumerate(results_list[:3], 1):
                        title = job.get("title", "N/A")
                        job_titles.append(title)
                        
                        loc = job.get("location", {})
                        if isinstance(loc, dict):
                            loc_name = loc.get("display_name", "N/A")
                        else:
                            loc_name = str(loc)
                        job_locations.append(loc_name)
                        
                        print(f"    {i}. {title}")
                        print(f"       Location: {loc_name}")
                else:
                    print("  (No jobs in results)")

                # Store result
                result_entry = {
                    "location_query": location,
                    "description": description,
                    "status_code": response.status_code,
                    "count": count,
                    "pages": pages,
                    "results_returned": len(results_list),
                    "titles": job_titles,
                    "locations": job_locations,
                }
                results.append(result_entry)

            else:
                print(f"❌ Error Response: {response.status_code}")
                print(f"Response: {response.text[:300]}")
                result_entry = {
                    "location_query": location,
                    "description": description,
                    "status_code": response.status_code,
                    "error": response.text[:200],
                }
                results.append(result_entry)

    except httpx.TimeoutException:
        print("❌ ERROR: Request timed out")
        results.append({
            "location_query": location,
            "description": description,
            "error": "Timeout",
        })
    except httpx.RequestError as e:
        print(f"❌ ERROR: {str(e)}")
        results.append({
            "location_query": location,
            "description": description,
            "error": f"RequestError: {str(e)}",
        })
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        results.append({
            "location_query": location,
            "description": description,
            "error": f"Exception: {str(e)}",
        })

print()
print()
print("=" * 90)
print("SUMMARY AND ANALYSIS")
print("=" * 90)

# Analyze patterns
print("\n1. JOBS FOUND BY LOCATION:")
print("-" * 90)
for r in results:
    count = r.get("count", "ERROR")
    location = r.get("location_query")
    print(f"  {location:30} → {count:5} jobs")

print("\n2. PATTERN ANALYSIS:")
print("-" * 90)

# Check if state name matters
city_only = {r["location_query"]: r.get("count", 0) for r in results if "Tamil Nadu" not in r["location_query"]}
city_with_state = {r["location_query"]: r.get("count", 0) for r in results if "Tamil Nadu" in r["location_query"]}

print("\nCity Only Results:")
for city, count in city_only.items():
    print(f"  {city:30} → {count:5} jobs")

print("\nCity + State Results:")
for city, count in city_with_state.items():
    print(f"  {city:30} → {count:5} jobs")

# Group by city
cities = ["Dindigul", "Tenkasi", "Coimbatore", "Madurai", "Tiruchirappalli"]
print("\n3. COMPARISON BY CITY:")
print("-" * 90)
for city in cities:
    city_only_result = next((r.get("count", 0) for r in results if r["location_query"] == city), None)
    city_state_result = next((r.get("count", 0) for r in results if r["location_query"] == f"{city}, Tamil Nadu"), None)
    
    print(f"\n{city}:")
    print(f"  City only:        {city_only_result:5} jobs")
    print(f"  City + State:     {city_state_result:5} jobs")
    
    if city_only_result == 0 and city_state_result == 0:
        print(f"  → NO JOBS (Adzuna has no listings for this city)")
    elif city_only_result == 0 and city_state_result > 0:
        print(f"  → FORMAT ISSUE: Must use 'City, State' format")
    elif city_only_result > 0 and city_state_result == 0:
        print(f"  → UNUSUAL: City-only works, but city+state doesn't")
    else:
        print(f"  → BOTH WORK (Adzuna accepts either format)")

# Final conclusions
print("\n4. CONCLUSIONS:")
print("-" * 90)

has_jobs_without_state = any(r.get("count", 0) > 0 for r in results if "Tamil Nadu" not in r["location_query"])
has_jobs_with_state = any(r.get("count", 0) > 0 for r in results if "Tamil Nadu" in r["location_query"])

print(f"\nAdzuna accepts 'City only' format: {has_jobs_without_state}")
print(f"Adzuna accepts 'City, State' format: {has_jobs_with_state}")

if not has_jobs_without_state and not has_jobs_with_state:
    print("\n🔴 ROOT CAUSE: Adzuna India database has NO jobs for these smaller cities.")
    print("   This is an Adzuna data coverage limitation, NOT an application bug.")
else:
    print("\n⚠️  ROOT CAUSE: Location format or specific city coverage issue detected.")

print("\n" + "=" * 90)
print("END OF DIAGNOSTIC TEST")
print("=" * 90)

# Save detailed results to JSON for later reference
output_file = "adzuna_diagnostic_results.json"
with open(output_file, "w") as f:
    json.dump({
        "timestamp": datetime.now().isoformat(),
        "country": COUNTRY,
        "tests": results,
        "summary": {
            "total_tests": len(results),
            "successful_tests": len([r for r in results if "error" not in r]),
            "failed_tests": len([r for r in results if "error" in r]),
        }
    }, f, indent=2)

print(f"\nDetailed results saved to: {output_file}")
