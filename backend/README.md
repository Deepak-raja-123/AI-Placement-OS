# AI Placement OS - Backend API Service

Production-ready, scalable FastAPI backend for **AI Placement OS** — an AI-powered personal placement coach for college students.

---

## 🚀 Tech Stack

- **Framework:** FastAPI (Python 3.11+)
- **Database:** PostgreSQL with SQLAlchemy 2.0 (Async) & AsyncPG
- **Database Migrations:** Alembic
- **Caching & Rate Limiting:** Redis
- **Security:** JWT (JSON Web Tokens), Passlib (Bcrypt)
- **Validation:** Pydantic v2
- **Testing:** Pytest, HTTPX, AioSQLite
- **Containerization:** Docker & Docker Compose

---

## 🛠️ Quickstart Local Setup

### 1. Clone & Setup Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt