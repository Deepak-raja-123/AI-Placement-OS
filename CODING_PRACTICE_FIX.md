# Coding Practice "Failed to Fetch" - Fix & Verification Guide

## FIXES APPLIED

### 1. CORS Configuration Fix
**File**: `backend/app/core/config.py`

**Problem**: Backend only allowed `http://localhost:3000` but frontend accessed from `http://127.0.0.1:3000`

**Solution**: Added both localhost and 127.0.0.1 variants
```python
CORS_ORIGINS: List[str] = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",      # ← NEW
    "http://localhost:5173",
    "http://127.0.0.1:5173",       # ← NEW
]
```

### 2. API URL Fallback Fix
**File**: `frontend/services/api.ts`

**Problem**: Fallback was `http://127.0.0.1:8001` (wrong port), should be `:8000`

**Solution**: Updated default and added enhanced error logging
```typescript
const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";  // ← FIXED
```

### 3. Improved Error Logging
**File**: `frontend/services/api.ts`

Added detailed logging to distinguish network vs HTTP errors
- Logs actual URL being requested
- Logs HTTP status and error text
- Logs network/parsing errors separately

---

## STEP-BY-STEP VERIFICATION

### PART 1: Backend Setup (5 mins)

#### 1.1 Start the Backend
```bash
cd c:\Users\KiTE\Videos\ai-placement-os\backend

# Ensure .env has DATABASE_URL set (uses PostgreSQL)
# If you need to use SQLite for testing, set: DATABASE_URL=sqlite:///./test.db

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Expected Output**:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

#### 1.2 Verify Backend is Running
Open in browser or curl:
```bash
curl http://127.0.0.1:8000/
```

**Expected**: JSON response with "API is running"
```json
{
  "message": "AI Placement OS API is running",
  "version": "1.0.0",
  "docs": "/docs"
}
```

#### 1.3 Seed Coding Problems
**IMPORTANT**: Do this in a NEW terminal while backend is running
```bash
cd c:\Users\KiTE\Videos\ai-placement-os\backend

$env:PYTHONPATH = "."
python seed_coding.py
```

**Expected Output**:
```
=== Seeding Coding Problems ===

  SEEDED  default_001 — Square of a Number (2 sample, 3 hidden)
  SEEDED  default_002 — Reverse a String (2 sample, 5 hidden)
  SEEDED  default_003 — Sum of Array Elements (2 sample, 5 hidden)
  SEEDED  default_004 — Find Maximum in an Array (2 sample, 5 hidden)
  SEEDED  default_005 — Count Vowels (2 sample, 5 hidden)

=== Done ===
```

#### 1.4 Test Coding API Endpoint (No Auth)
```bash
curl http://127.0.0.1:8000/api/v1/coding/problems
```

**Expected**: Either
- If endpoint is public: Array of coding problems
- If endpoint requires auth: 401 Unauthorized (expected, we'll provide token in step 2)

#### 1.5 Check Swagger Docs
Open browser: `http://127.0.0.1:8000/docs`
- Scroll to "Coding" section
- Verify endpoints are listed:
  - GET /api/v1/coding/problems
  - POST /api/v1/coding/execute
  - POST /api/v1/coding/ai-review
  - GET /api/v1/coding/progress

---

### PART 2: Frontend Setup (5 mins)

#### 2.1 Verify .env.local
**File**: `frontend/.env.local`

Should contain:
```
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

If this was recently changed, you MUST restart the dev server (step 2.3).

#### 2.2 Build Frontend
```bash
cd c:\Users\KiTE\Videos\ai-placement-os\frontend

npm run build
```

**Expected**: Build completes successfully
```
✓ Compiled successfully
✓ Finished TypeScript
```

#### 2.3 Start Frontend Dev Server
In a NEW terminal:
```bash
cd c:\Users\KiTE\Videos\ai-placement-os\frontend

npm run dev
```

**Expected**:
```
▲ Next.js 16.2.12
  - Local:        http://localhost:3000
  - Environments: .env.local
```

---

### PART 3: End-to-End Testing (10 mins)

#### 3.1 Open Application
Browser: `http://localhost:3000`

**Expected**: Onboarding or login page loads

#### 3.2 Login to Application
Use test credentials or create account

#### 3.3 Navigate to Coding Practice
Click "Coding" in sidebar or navigate to:
```
http://localhost:3000/coding
```

#### 3.4 Verify No Console Errors
Open browser DevTools: `F12`
- Go to Console tab
- Should NOT see:
  - "Failed to fetch"
  - CORS errors
  - "Cannot find module"

#### 3.5 Verify Problem List Loads
**Expected on /coding page**:
- Problem list visible with problem cards
- Shows: "Square of a Number", "Reverse a String", etc.
- Each card shows difficulty, topic, company tags
- "Solve" button is clickable

#### 3.6 Check Network Tab
In DevTools Network tab, look for requests to:
```
http://127.0.0.1:8000/api/v1/coding/problems
```

**Expected**:
- Status: 200 OK
- Response: Array of problem objects
- Headers include: Authorization Bearer token

#### 3.7 Click "Solve" on First Problem
Expected behavior:
- Problem detail page loads
- Description displays correctly
- Sample test cases shown
- Code editor visible (Monaco)
- Language selector works
- No "Failed to fetch" error

#### 3.8 Test Code Execution
1. Write simple Python code in editor:
   ```python
   n = int(input())
   print(n * n)
   ```

2. Click "Run" button

3. Expected: 
   - Execution result shows
   - Test cases pass (or show expected fail message)
   - Shows runtime in milliseconds
   - No network errors

#### 3.9 Test AI Review
Click "AI Review" button

Expected:
- Code quality score displayed
- Time/space complexity shown
- AI suggestions listed
- No "Failed to fetch" error

#### 3.10 Verify Network Requests Go to Correct Backend
All requests in DevTools Network tab should show:
```
http://127.0.0.1:8000/api/v1/...
```

NOT:
- http://localhost:3000/api/v1/...
- http://127.0.0.1:8001/...
- http://127.0.0.1:3000/...

---

## TROUBLESHOOTING

### "Still Getting Failed to Fetch" ?

#### Check 1: Browser Console
```
F12 → Console → Look for exact error
```

Expected error log format:
```
Network or parsing error: {
  url: "http://127.0.0.1:8000/api/v1/coding/problems",
  error: "..."
}
```

#### Check 2: Backend Running?
```bash
curl http://127.0.0.1:8000/
```
Should return JSON, not connection refused.

#### Check 3: Frontend Accessing Correct URL?
In browser console:
```javascript
console.log(document.cookie);
console.log(localStorage.getItem('access_token'));
```

#### Check 4: CORS Issue?
Error in browser console:
```
Access to XMLHttpRequest at 'http://127.0.0.1:8000/...'
from origin 'http://localhost:3000' has been blocked by CORS policy
```

If this appears:
- Backend config wasn't reloaded
- Restart backend: Kill uvicorn and restart with `python -m uvicorn ...`

#### Check 5: Authentication Issue?
Error in console:
```
API Error 401: Unauthorized
```

This is EXPECTED if not logged in.
- Must login first on /login
- Token automatically stored in localStorage
- Then retry /coding

#### Check 6: Database Empty?
If problems don't load:
- Run seed script (section 1.3)
- Verify postgres/database is running
- Check DATABASE_URL in backend/.env

#### Check 7: Wrong Env Variable?
```bash
# Check frontend .env.local
cat frontend/.env.local | grep NEXT_PUBLIC_API_URL

# If it changed, you MUST restart npm run dev
```

---

## FINAL VERIFICATION CHECKLIST

- [ ] Backend running on `http://127.0.0.1:8000`
- [ ] Frontend running on `http://localhost:3000`
- [ ] CORS allows both localhost and 127.0.0.1
- [ ] API_URL defaults to `:8000` (not `:8001`)
- [ ] Coding problems seeded in database
- [ ] Can login to application
- [ ] Can navigate to `/coding`
- [ ] Problem list loads without "Failed to fetch"
- [ ] Can click "Solve" on a problem
- [ ] Can edit code in Monaco editor
- [ ] Can click "Run" and get execution result
- [ ] Can click "AI Review" and get feedback
- [ ] Network tab shows requests to `http://127.0.0.1:8000/api/v1/...`
- [ ] No browser console errors about CORS or network failures

---

## SUMMARY OF CHANGES

### Backend (`backend/app/core/config.py`)
- Added `http://127.0.0.1:3000` to CORS origins
- Added `http://127.0.0.1:5173` to CORS origins (for Vite dev server if used)

### Frontend (`frontend/services/api.ts`)
- Fixed API_URL default from `:8001` to `:8000`
- Added detailed error logging with URL, status, and error text
- Wrapped fetch in try-catch for better error handling

### Database
- Seed script `backend/seed_coding.py` includes 5 coding problems
- All models support hints, XP rewards, estimated time

### API Endpoints Ready
- `GET /api/v1/coding/problems` - List problems
- `GET /api/v1/coding/problems/{id}` - Get problem detail with hints
- `POST /api/v1/coding/execute` - Execute code with test cases
- `POST /api/v1/coding/ai-review` - AI code review
- `GET /api/v1/coding/progress` - User's coding progress

---

## NEXT STEPS

Once verified:
1. Test with actual coding submission flow
2. Verify progress tracking works (attempts, XP earned)
3. Verify hints display correctly when toggled
4. Expand seed data if needed (currently 5 problems)
5. Consider adding more problem categories
