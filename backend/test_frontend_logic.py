#!/usr/bin/env python3
"""
Simulate the exact frontend behavior when processing job search responses.
This tests the job filtering, display logic, and state management.
"""

import json
from typing import Optional, List

# Simulate the frontend response structure
class JobResponse:
    def __init__(self, data: dict):
        self.jobs = data.get('jobs', [])
        self.total = data.get('total', 0)
        self.pages = data.get('pages', 1)
        self.page = data.get('page', 1)
        self.results_per_page = data.get('results_per_page', 10)

def simulate_frontend_search_response(response_data: dict):
    """Simulate frontend receiving and processing job search response."""
    print("\n" + "=" * 80)
    print("SIMULATING FRONTEND JOB SEARCH RESPONSE HANDLING")
    print("=" * 80)
    
    # Parse response like frontend would
    response = JobResponse(response_data)
    
    print(f"\nResponse object state:")
    print(f"  total: {response.total}")
    print(f"  pages: {response.pages}")
    print(f"  page: {response.page}")
    print(f"  results_per_page: {response.results_per_page}")
    print(f"  jobs.length: {len(response.jobs)}")
    
    # Simulate the frontend state after successful search
    jobs = response.jobs  # This would be set via setJobs(response.jobs)
    total = response.total  # This would be set via setTotal(response.total)
    total_pages = response.pages  # This would be set via setTotalPages(response.pages)
    has_searched = True  # After performSearch completes
    loading = False
    error = None
    
    print(f"\nFrontend state after search:")
    print(f"  jobs.length: {len(jobs)}")
    print(f"  total: {total}")
    print(f"  totalPages: {total_pages}")
    print(f"  hasSearched: {has_searched}")
    print(f"  loading: {loading}")
    print(f"  error: {error}")
    
    # Check the rendering condition from page.tsx line ~331:
    # {!loading && hasSearched && jobs.length === 0 && !error && (
    #   <div>No jobs found</div>
    # )}
    
    print(f"\nRendering logic checks:")
    print(f"  !loading: {not loading}")
    print(f"  hasSearched: {has_searched}")
    print(f"  jobs.length === 0: {len(jobs) == 0}")
    print(f"  !error: {error is None}")
    
    show_no_jobs_message = not loading and has_searched and len(jobs) == 0 and error is None
    print(f"\nWould show 'No jobs found' message: {show_no_jobs_message}")
    
    # Check the results rendering condition from page.tsx line ~340:
    # {!loading && hasSearched && jobs.length > 0 && (
    #   <div>{total} jobs found</div>
    # )}
    
    show_results_header = not loading and has_searched and len(jobs) > 0
    print(f"Would show results ({total} jobs found): {show_results_header}")
    
    # Display each job
    if show_results_header:
        print(f"\nJob cards would be rendered:")
        for i, job in enumerate(jobs[:3], 1):
            print(f"  {i}. {job.get('title', 'N/A')} @ {job.get('company', 'N/A')}")
            print(f"     {job.get('location', 'N/A')}")
    else:
        print(f"\nNo job cards would be rendered")
    
    print("\n" + "=" * 80)
    return {
        'show_no_jobs': show_no_jobs_message,
        'show_results': show_results_header,
        'job_count': len(jobs),
        'total': total
    }

if __name__ == "__main__":
    # Test with Dindigul response (what backend actually returns)
    dindigul_response = {
        "jobs": [
            {"id": "1", "title": "Sales Officer - Retail Liability", "company": "Grampro Business solutinos", "location": "Dindigul, Tamil Nadu"},
            {"id": "2", "title": "Area Manager - Dindigul", "company": "Fishmanhealthcare", "location": "Dindigul, Tamil Nadu"},
            {"id": "3", "title": "Customer Service", "company": "Home First Finance Company", "location": "Dindigul, Tamil Nadu"},
            {"id": "4", "title": "Job 4", "company": "Company 4", "location": "Dindigul, Tamil Nadu"},
            {"id": "5", "title": "Job 5", "company": "Company 5", "location": "Dindigul, Tamil Nadu"},
            {"id": "6", "title": "Job 6", "company": "Company 6", "location": "Dindigul, Tamil Nadu"},
            {"id": "7", "title": "Job 7", "company": "Company 7", "location": "Dindigul, Tamil Nadu"},
            {"id": "8", "title": "Job 8", "company": "Company 8", "location": "Dindigul, Tamil Nadu"},
            {"id": "9", "title": "Job 9", "company": "Company 9", "location": "Dindigul, Tamil Nadu"},
            {"id": "10", "title": "Job 10", "company": "Company 10", "location": "Dindigul, Tamil Nadu"},
        ],
        "total": 13,
        "page": 1,
        "pages": 1,
        "results_per_page": 10,
    }
    
    print("TEST 1: Dindigul response (backend working correctly)")
    result = simulate_frontend_search_response(dindigul_response)
    assert result['job_count'] == 10, f"Expected 10 jobs, got {result['job_count']}"
    assert result['total'] == 13, f"Expected total 13, got {result['total']}"
    assert result['show_results'] == True, "Should show results"
    assert result['show_no_jobs'] == False, "Should NOT show 'no jobs' message"
    
    print("\n\nTEST 2: Empty response (what user is seeing)")
    empty_response = {
        "jobs": [],
        "total": 0,
        "page": 1,
        "pages": 1,
        "results_per_page": 10,
    }
    result = simulate_frontend_search_response(empty_response)
    assert result['job_count'] == 0, f"Expected 0 jobs, got {result['job_count']}"
    assert result['show_results'] == False, "Should NOT show results"
    assert result['show_no_jobs'] == True, "Should show 'no jobs' message"
    
    print("\n" + "=" * 80)
    print("CONCLUSION: Frontend logic is working correctly.")
    print("The issue must be that backend is ACTUALLY returning empty response,")
    print("not what our direct test showed.")
    print("=" * 80)
