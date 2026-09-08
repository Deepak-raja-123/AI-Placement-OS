#!/usr/bin/env python3
"""
Test the complete flow from frontend request through backend to display.
This simulates exactly what happens when a user searches for jobs.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.adzuna_service import adzuna_service
from app.schemas.job import JobSearchResponse

async def test_flow():
    """Test complete flow for Dindigul."""
    print("=" * 80)
    print("TESTING COMPLETE FLOW: Dindigul Job Search")
    print("=" * 80)
    
    # Step 1: Call Adzuna service with Dindigul
    print("\n[STEP 1] Calling adzuna_service.search_jobs(location='Dindigul')")
    result = adzuna_service.search_jobs(location="Dindigul")
    
    print(f"  Status: Success")
    print(f"  Total jobs: {result['total']}")
    print(f"  Page: {result['page']}")
    print(f"  Pages: {result['pages']}")
    print(f"  Results returned: {len(result['jobs'])}")
    
    if result['jobs']:
        print(f"\n  First 3 jobs:")
        for i, job in enumerate(result['jobs'][:3], 1):
            print(f"    {i}. {job.get('title', 'N/A')} @ {job.get('company', 'N/A')}")
            print(f"       Location: {job.get('location', 'N/A')}")
            print(f"       Keys: {list(job.keys())}")
    
    # Step 2: Try to create JobSearchResponse (what backend returns)
    print(f"\n[STEP 2] Creating JobSearchResponse object")
    try:
        # Simulate what the backend does
        response = JobSearchResponse(**result)
        print(f"  Status: Success")
        print(f"  Response jobs count: {len(response.jobs)}")
        print(f"  Response total: {response.total}")
        print(f"  Response pages: {response.pages}")
        
        if response.jobs:
            print(f"\n  Response jobs (first 3):")
            for i, job in enumerate(response.jobs[:3], 1):
                print(f"    {i}. {job.title} @ {job.company}")
                print(f"       Location: {job.location}")
    except Exception as e:
        print(f"  Status: ERROR")
        print(f"  Error: {e}")
        print(f"  Result dict: {json.dumps(result, indent=2, default=str)}")
        return False
    
    # Step 3: Simulate frontend receiving response
    print(f"\n[STEP 3] Frontend receives response")
    response_json = response.model_dump()
    print(f"  Total jobs in response: {response_json['total']}")
    print(f"  Jobs array length: {len(response_json['jobs'])}")
    
    if response_json['total'] == 0:
        print(f"  ISSUE DETECTED: total=0 but we know Adzuna returns 13!")
    elif len(response_json['jobs']) == 0:
        print(f"  ISSUE DETECTED: jobs array empty but total={response_json['total']}!")
    else:
        print(f"  Status: OK - {len(response_json['jobs'])} jobs in array")
    
    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)
    return result['total'] > 0 and len(response.jobs) > 0

if __name__ == "__main__":
    success = asyncio.run(test_flow())
    sys.exit(0 if success else 1)
