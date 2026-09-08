#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.adzuna_service import adzuna_service

print("TEST 1: Dindigul")
result = adzuna_service.search_jobs(location="Dindigul")
print(f"Total: {result['total']}, Jobs returned: {len(result['jobs'])}")

print("\nTEST 2: Tenkasi")
result = adzuna_service.search_jobs(location="Tenkasi")
print(f"Total: {result['total']}, Jobs returned: {len(result['jobs'])}")

print("\nTEST 3: Coimbatore")
result = adzuna_service.search_jobs(location="Coimbatore")
print(f"Total: {result['total']}, Jobs returned: {len(result['jobs'])}")

print("\nTEST 4: None location")
result = adzuna_service.search_jobs(location=None)
print(f"Total: {result['total']}, Jobs returned: {len(result['jobs'])}")

print("\nTEST 5: Empty string location")
result = adzuna_service.search_jobs(location="")
print(f"Total: {result['total']}, Jobs returned: {len(result['jobs'])}")
