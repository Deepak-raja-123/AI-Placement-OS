#!/usr/bin/env python3
"""
Test if there's a discrepancy between direct service call and API endpoint call.
This will help identify if authentication, error handling, or response processing
is causing the empty results.
"""

import asyncio
import sys
from pathlib import Path
import logging
import json

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging to see any errors
logging.basicConfig(level=logging.DEBUG, format='%(name)s - %(levelname)s - %(message)s')

from app.services.adzuna_service import adzuna_service
from app.schemas.job import JobSearchResponse

def test_direct_service_call():
    """Test 1: Direct call to adzuna_service (working)."""
    print("\n" + "=" * 80)
    print("TEST 1: Direct adzuna_service.search_jobs() call")
    print("=" * 80)
    
    try:
        result = adzuna_service.search_jobs(location="Dindigul")
        print(f"✓ Success")
        print(f"  total: {result['total']}")
        print(f"  jobs returned: {len(result['jobs'])}")
        return result
    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_pydantic_validation(result):
    """Test 2: Validate with Pydantic schema (what API returns)."""
    print("\n" + "=" * 80)
    print("TEST 2: Pydantic JobSearchResponse validation")
    print("=" * 80)
    
    if not result:
        print("Skipped (previous test failed)")
        return None
    
    try:
        response = JobSearchResponse(**result)
        print(f"✓ Success")
        print(f"  jobs: {len(response.jobs)}")
        print(f"  total: {response.total}")
        return response.model_dump()
    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_response_serialization(response_dict):
    """Test 3: Check if response can be serialized properly."""
    print("\n" + "=" * 80)
    print("TEST 3: Response serialization (what would be sent to frontend)")
    print("=" * 80)
    
    if not response_dict:
        print("Skipped (previous test failed)")
        return
    
    try:
        json_str = json.dumps(response_dict, default=str)
        parsed = json.loads(json_str)
        print(f"✓ Success")
        print(f"  Serialized jobs count: {len(parsed['jobs'])}")
        print(f"  Serialized total: {parsed['total']}")
        print(f"  JSON size: {len(json_str)} bytes")
    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()

def test_empty_location():
    """Test 4: What happens with empty/None location."""
    print("\n" + "=" * 80)
    print("TEST 4: Empty/None location handling")
    print("=" * 80)
    
    try:
        result = adzuna_service.search_jobs(location=None)
        print(f"✓ None location: {result['total']} jobs")
    except Exception as e:
        print(f"✗ None location failed: {e}")
    
    try:
        result = adzuna_service.search_jobs(location="")
        print(f"✓ Empty location: {result['total']} jobs")
    except Exception as e:
        print(f"✗ Empty location failed: {e}")

def test_various_locations():
    """Test 5: Test multiple locations to see if pattern emerges."""
    print("\n" + "=" * 80)
    print("TEST 5: Multiple locations")
    print("=" * 80)
    
    locations = ["Dindigul", "Tenkasi", "Madurai", "", None]
    for loc in locations:
        try:
            result = adzuna_service.search_jobs(location=loc)
            print(f"  '{loc}': {result['total']} jobs found")
        except Exception as e:
            print(f"  '{loc}': ERROR - {e}")

def test_with_optional_params():
    """Test 6: What if optional params are causing issues."""
    print("\n" + "=" * 80)
    print("TEST 6: With optional parameters")
    print("=" * 80)
    
    try:
        # Test with full_time filter
        result = adzuna_service.search_jobs(location="Dindigul", full_time=True)
        print(f"✓ With full_time=True: {result['total']} jobs")
    except Exception as e:
        print(f"✗ With full_time=True: {e}")
    
    try:
        # Test with salary_min filter
        result = adzuna_service.search_jobs(location="Dindigul", salary_min=100000)
        print(f"✓ With salary_min=100000: {result['total']} jobs")
    except Exception as e:
        print(f"✗ With salary_min=100000: {e}")
    
    try:
        # Test with invalid category
        result = adzuna_service.search_jobs(location="Dindigul", category="nonexistent")
        print(f"✓ With category=nonexistent: {result['total']} jobs")
    except Exception as e:
        print(f"✗ With category=nonexistent: {e}")

if __name__ == "__main__":
    print("\nDIAGNOSTIC TEST: Service vs API Response Handling")
    
    result1 = test_direct_service_call()
    result2 = test_pydantic_validation(result1)
    test_response_serialization(result2)
    test_empty_location()
    test_various_locations()
    test_with_optional_params()
    
    print("\n" + "=" * 80)
    print("DIAGNOSTIC COMPLETE")
    print("=" * 80)
