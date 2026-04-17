# automate_workflow_1

A full-stack workflow management system for uploading, validating, and visualizing n8n-style workflow definitions.

**Repository:** https://github.com/shreyashsingh99/automate_workflow_1

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.9+, FastAPI, SQLAlchemy 2.0, SQLite |
| Frontend | React 18, TypeScript, Vite, React Flow, Tailwind CSS, TanStack Query |
| Auth | JWT (python-jose + passlib/bcrypt) |
| Testing | pytest + httpx |

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm

### 1. Backend

```bash
cd backend

# Create virtual environment and install dependencies
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run the server (creates SQLite DB on first start)
uvicorn app.main:app --reload --port 8000
```

The API is available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run the dev server (proxies API calls to :8000)
npm run dev
```

Open `http://localhost:5173` in your browser.

### 3. Run Tests

```bash
cd backend
source venv/bin/activate
pytest tests/ -v
```

## Architecture

```
workflow-engine/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app, CORS, lifespan
│   │   ├── config.py          # Settings (env-configurable)
│   │   ├── database.py        # SQLAlchemy engine + session
│   │   ├── models.py          # User + Workflow ORM models
│   │   ├── schemas.py         # Pydantic request/response models
│   │   ├── auth.py            # JWT + password hashing
│   │   ├── routers/
│   │   │   ├── auth.py        # POST /auth/register, /auth/login
│   │   │   └── workflows.py   # CRUD + upload endpoints
│   │   └── services/
│   │       └── validator.py   # n8n workflow validation logic
│   ├── tests/                 # 28 tests (validator + API)
│   ├── data/                  # Sample workflow JSON files
│   └── requirements.txt
└── frontend/
    └── src/
        ├── api/client.ts      # Axios + JWT interceptor
        ├── types/workflow.ts  # TypeScript interfaces
        ├── hooks/             # React Query hooks
        ├── components/        # UI components
        └── pages/             # Route pages
```

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | No | Create account |
| POST | `/auth/login` | No | Get JWT token |
| POST | `/workflows/upload` | Yes | Upload 1+ JSON files |
| GET | `/workflows` | Yes | List all workflows |
| GET | `/workflows/{id}` | Yes | Get full workflow |
| DELETE | `/workflows/{id}` | Yes | Delete a workflow |

## Database Design

Hybrid approach: workflows are stored with the **full JSON definition** (preserving fidelity) plus denormalized columns (`name`, `node_count`, `is_active`) for efficient listing and filtering without deserializing every blob. The workflow `id` from the n8n JSON is used as the primary key, enabling upsert on re-upload.

## Validation Rules

Each workflow is validated for:

1. Required fields: `id`, `name` (non-empty), `nodes` (non-empty array), `connections` (object)
2. Node integrity: each node must have `id`, `name`, `type`, `position` (2-element array)
3. Uniqueness: no duplicate node IDs or names within a workflow
4. Connection integrity: source keys and target node references must match existing node names
5. File-level: max 5 MB, must be valid JSON

**Partial failure handling**: when a file contains multiple workflows, valid ones are saved and invalid ones return specific error messages.

## Bonus Feature: Workflow Diff on Re-upload

When a workflow with an existing ID is uploaded again, the system computes and returns a structured diff showing:
- **Added nodes**: new nodes not in the previous version
- **Removed nodes**: nodes that were deleted
- **Modified nodes**: nodes with changed parameters or configuration

This helps teams understand exactly what changed before overwriting a workflow.

## Security

- JWT-based authentication on all workflow endpoints
- File upload: max 5 MB, content-type validation, JSON parsing guards
- Input sanitization (HTML escaping) in validation error messages
- SQL injection protection via SQLAlchemy parameterized queries
- CORS restricted to frontend origin
- Rate limiting on auth endpoints (slowapi)

## Sample Data

Three test files are included in `backend/data/`:
- `workflows_set1.json` — 3 valid workflows
- `workflows_set2.json` — 2 valid workflows
- `workflows_invalid.json` — Mix of valid and invalid workflows (tests partial failure)
# workflow-engine
