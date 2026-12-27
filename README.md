<p align="center">
  <img src="docs/assets/github/hero-banner.svg" alt="AI Placement OS — Your AI-powered placement preparation companion." width="100%" />
</p>

<p align="center">
  <img src="docs/assets/github/typing-tagline.svg" alt="Prepare Smarter. Practice Consistently. Track Your Progress. Get Placement Ready." width="540" />
</p>

<p align="center">
  <a href="#-feature-showcase"><strong>Features</strong></a> ·
  <a href="#-tech-stack"><strong>Tech Stack</strong></a> ·
  <a href="#-quickstart-local-setup"><strong>Quickstart</strong></a> ·
  <a href="#project-directory-structure"><strong>Structure</strong></a> ·
  <a href="#running-and-testing"><strong>Testing</strong></a> ·
  <a href="#-repository--activity"><strong>Repository</strong></a>
</p>

# AI Placement OS - Backend API Service

FastAPI backend with modular APIs, authentication, database integration, and ongoing development for **AI Placement OS** — an AI-powered personal placement coach for college students.

<p align="center">
  <img src="docs/assets/github/section-divider.svg" alt="" width="100%" />
</p>

## 🚀 Tech Stack

<p align="center">
  <img src="docs/assets/github/badge-nextjs.svg" alt="Next.js" height="40" />
  <img src="docs/assets/github/badge-typescript.svg" alt="TypeScript" height="40" />
  <img src="docs/assets/github/badge-tailwindcss.svg" alt="Tailwind CSS" height="40" />
  <img src="docs/assets/github/badge-fastapi.svg" alt="FastAPI" height="40" />
  <img src="docs/assets/github/badge-postgresql.svg" alt="PostgreSQL" height="40" />
  <img src="docs/assets/github/badge-redis.svg" alt="Redis" height="40" />
  <img src="docs/assets/github/badge-docker.svg" alt="Docker" height="40" />
</p>

- **Framework:** FastAPI (Python 3.11+)
- **Database:** PostgreSQL with SQLAlchemy 2.0 (Async) & AsyncPG
- **Database Migrations:** Alembic
- **Caching & Rate Limiting:** Redis
- **Security:** JWT (JSON Web Tokens), Passlib (Bcrypt)
- **Validation:** Pydantic v2
- **Testing:** Pytest, HTTPX, AioSQLite
- **Containerization:** Docker & Docker Compose

<p align="center">
  <img src="docs/assets/github/section-divider.svg" alt="" width="100%" />
</p>

## ✨ Feature Showcase

| | Feature | Overview | Route |
| :---: | :--- | :--- | :--- |
| <img src="docs/assets/github/icon-mentor.svg" alt="AI Mentor" width="40" height="40" /> | **AI Mentor** | Interactive chat interface for placement preparation questions and study guidance. | `/mentor` |
| <img src="docs/assets/github/icon-roadmap.svg" alt="Personalized Learning Roadmap" width="40" height="40" /> | **Personalized Learning Roadmap** | Structured preparation roadmap with topic-level completion tracking. | `/roadmap` |
| <img src="docs/assets/github/icon-coding.svg" alt="Coding Practice" width="40" height="40" /> | **Coding Practice** | Multi-language workspace (Python, C, C++, Java, JavaScript) executing code in an isolated Docker sandbox (`ai-placement-code-runner:1.0`) with test cases and submission history. | `/coding` |
| <img src="docs/assets/github/icon-aptitude.svg" alt="Aptitude Preparation" width="40" height="40" /> | **Aptitude Preparation** | Session-based and daily aptitude quizzes with server-side grading, category stats, accuracy, and streak tracking. | `/aptitude` |
| <img src="docs/assets/github/icon-interview.svg" alt="Mock Interviews" width="40" height="40" /> | **Mock Interviews** | Guided mock interview session flow supporting question starts and answer submissions. | `/interview` |
| <img src="docs/assets/github/icon-resume.svg" alt="Resume Analysis" width="40" height="40" /> | **Resume Analysis** | JWT-protected PDF resume upload and analysis returning ATS score, matched keywords, and recommendations (requires Gemini API connectivity). | `/resume` |
| <img src="docs/assets/github/icon-readiness.svg" alt="Placement Readiness Score" width="40" height="40" /> | **Placement Readiness Score** | Weighted overall readiness score (0–100%) with skill breakdown and historical trend tracking across dashboard and analytics views. | `/dashboard`, `/analytics` |

<p align="center">
  <img src="docs/assets/github/section-divider.svg" alt="" width="100%" />
</p>

## 📊 Repository & Activity

Quick links to repository activity on GitHub:

- **Repository:** [Deepak-raja-123/AI-Placement-OS](https://github.com/Deepak-raja-123/AI-Placement-OS)
- **Commit History:** [Commits](https://github.com/Deepak-raja-123/AI-Placement-OS/commits)
- **Contributors:** [Contributors Graph](https://github.com/Deepak-raja-123/AI-Placement-OS/graphs/contributors)
- **Pulse & Activity:** [Repository Pulse](https://github.com/Deepak-raja-123/AI-Placement-OS/pulse)
- **Issues:** [Issue Tracker](https://github.com/Deepak-raja-123/AI-Placement-OS/issues)

> _Note: External dynamic stats cards and contribution-graph widgets are intentionally not embedded so the README renders cleanly without API keys or broken cards if the repository is private or viewed offline._

<p align="center">
  <img src="docs/assets/github/section-divider.svg" alt="" width="100%" />
</p>

## 🛠️ Quickstart Local Setup

### 1. Clone & Setup Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Global Events

The Events page reads normalized records from the existing `hackathons` table,
preserving previously collected hackathons. Apply the additive migration before
starting the updated API:

```powershell
cd backend
alembic upgrade head
uvicorn app.main:app --reload
```

Set these values in `backend/.env` (never in a `NEXT_PUBLIC_*` variable):

```dotenv
TICKETMASTER_API_KEY=your_ticketmaster_api_key
TICKETMASTER_REQUEST_TIMEOUT=10
EVENT_SYNC_INTERVAL_MINUTES=60
EVENT_SYNC_MAX_PAGES=5
PUBLIC_HACKATHON_SYNC_ENABLED=true
PUBLIC_HACKATHON_SYNC_INTERVAL_MINUTES=60
```

The key is read only by FastAPI. A successful provider response is cached in the
database; the next Events request refreshes it after the configured interval.
Administrators can also refresh immediately with
`POST /api/v1/events/sync`. Refreshes are additive/upsert-only: an empty or
failed provider response never deletes stored events. The page size is capped
at 200 per provider request, and the default synchronization limit is five
pages; increase `EVENT_SYNC_MAX_PAGES` (maximum 20) if needed.

Examples:

```text
GET /api/v1/events?search=AI&country_code=US&start_date=2026-11-01&page=1&page_size=24
GET /api/v1/events?category=Hackathons&city=Chennai
GET /api/v1/events/categories
GET /api/v1/events/sources
GET /api/v1/events/{event_id}
```

Ticketmaster Discovery API supports keyword, country-code, city, date-range,
classification, pagination, sorting and event-detail requests. Country names
are matched against cached records; Ticketmaster's API filter uses the
two-letter country code. Delivery mode, free/paid status and registration
deadlines are not consistently supplied and remain unknown when the provider
does not provide them. Devfolio and Unstop are integrated through low-volume,
cached public discovery: Devfolio's public hackathon directory and Unstop's
public `/api/public/*` path are accessible without an API key or OAuth token
in this implementation. Unstop does not publish an official developer
contract for this endpoint, so its use remains subject to the platform's
terms and robots rules; private/authenticated endpoints are not used.
Event refreshes are bounded by
`PUBLIC_HACKATHON_SYNC_INTERVAL_MINUTES`. Eventbrite and Meetup are not
integrated because their current account/API permissions have not been
configured. New providers should implement the async contract in
`backend/app/services/events/provider.py`, normalize into the shared event
columns, and preserve source attribution and the source event identifier.

Run the frontend from `frontend` with `npm run dev`; run a production compile
with `npm run build`. Existing `/hackathons` bookmarks redirect to the Events
page with the Hackathons category selected.

---

## Project Directory Structure

| Path | Purpose |
| --- | --- |
| `backend/app` | FastAPI application source (`api/`, `cli/`, `core/`, `middleware/`, `models/`, `prompts/`, `schemas/`, `services/`, `utils/`). |
| `backend/alembic` | Alembic migration environment (`env.py`, `script.py.mako`) and versioned schema migrations (`versions/`). |
| `backend/data` | Required static JSON question banks (`aptitude_questions.json`, `interview_questions.json`). |
| `backend/tests` | Automated pytest suite and test fixtures (`fixtures/`). |
| `backend/scripts/data` | Dataset import, conversion, analysis, validation, and seeding scripts (run manually). |
| `backend/scripts/manual` | Ad-hoc diagnostic and manual verification scripts (excluded from pytest discovery). |
| `frontend/app` | Next.js App Router pages, layouts, and route segments. |
| `frontend/components` | Shared and feature-scoped React UI components. |
| `frontend/services` | Frontend API client modules communicating with the FastAPI backend. |
| `docs/reports` | Archived investigation, audit, and fix reports (see also `docs/code-runner-operations.md`). |
| `artifacts/diagnostics` | Local diagnostic logs and test/build output artifacts (git-ignored). |
| `docker/code-runner` | Multi-language sandbox `Dockerfile` and `.dockerignore` for `ai-placement-code-runner:1.0`. |

---

## Running and Testing

### Backend (Local Python)

```powershell
cd backend
python -m venv venv
venv\Scripts\activate  # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

### Backend (Docker Compose)

Uses `backend/docker-compose.yml` (`backend` on `:8000`, `db` PostgreSQL 16 on `:5432`, `redis` Redis 7 on `:6379`):

```powershell
cd backend
docker compose up --build
```

### Frontend (Next.js)

Scripts from `frontend/package.json`:

```powershell
cd frontend
npm run dev    # development server
npm run build  # production build
npm run start  # start production build
npm run lint   # ESLint
```

### Backend Tests

`backend/pytest.ini` configures `testpaths = tests` and the `docker` marker:

```powershell
cd backend
# Offline unit and API tests (no Docker Engine required)
.\venv\Scripts\python.exe -m pytest -m "not docker"

# Live Docker sandbox integration tests (requires Docker Engine and ai-placement-code-runner:1.0)
.\venv\Scripts\python.exe -m pytest -m docker

# Full backend test suite
.\venv\Scripts\python.exe -m pytest
```

For Docker code-runner image configuration (`CODE_RUNNER_IMAGE`, `CODE_RUNNER_IMAGE_DIGEST`) and safe orphan container cleanup, see [`docs/code-runner-operations.md`](docs/code-runner-operations.md).