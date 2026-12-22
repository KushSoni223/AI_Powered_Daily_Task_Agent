# AI-Powered Daily Task Agent

A task and project management workspace for developers. The app combines a
Next.js frontend with a FastAPI backend, persistent project/task data, time
tracking, productivity insights, and AI-assisted planning.

## Features

- Register and sign in with token-based authentication
- Create and manage projects and tasks
- Track time entries and compare actual work against estimates
- View task analytics, due dates, overdue work, and smart task ordering
- Use AI features for recommendations, task estimates, task breakdowns,
  completion predictions, task prioritization, daily planning, standups, and
  risk analysis
- Upload project documents and ask project-specific questions
- Review productivity insights and update account details

AI-powered generation uses Gemini when `GEMINI_API_KEY` is configured. Some
planning and analysis features have local fallbacks when the key is absent;
those fallback results are rule-based rather than AI-generated.
Login access tokens expire after one day by default. Set
`ACCESS_TOKEN_EXPIRE_MINUTES` to customize that lifetime.

## Requirements

- Python 3.11 or newer
- Node.js and npm
- A Gemini API key for Gemini-powered responses (optional for local development)

## Setup

### Backend

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

mkdir -p storage
export DATABASE_URL="sqlite:///storage/ai_task_agent.db"
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
# Optional: enable Gemini-powered features
export GEMINI_API_KEY="your-gemini-api-key"

python -m uvicorn app.main:app --reload
```

The database schema is initialized when the API starts. The SQLite database,
uploaded documents, and vector-search data are local runtime data and are
excluded from Git.

The API is available at <http://127.0.0.1:8000>. Interactive API documentation
is at <http://127.0.0.1:8000/docs>.

For PostgreSQL, set `DATABASE_URL` to a SQLAlchemy PostgreSQL URL supported by
the installed `psycopg` driver.

### Frontend

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open <http://localhost:3000>. The frontend currently calls the API at
`http://127.0.0.1:8000`; run the backend there for local development. The API
allows the local frontend origins `http://localhost:3000` and
`http://127.0.0.1:3000`.

## Tests and checks

Backend tests:

```bash
python -m pip install pytest
DATABASE_URL="sqlite:///storage/ai_task_agent.db" \
SECRET_KEY="replace-with-a-random-secret-at-least-32-characters" \
python -m pytest -q
```

Tests that call Gemini require `GEMINI_API_KEY` and network access to the
provider.

Frontend checks:

```bash
cd frontend
npm run lint
npm run build
```

## Project layout

```text
app/       FastAPI routes, schemas, database, and services
frontend/  Next.js application and UI
tests/     Backend tests
storage/   Local database, uploaded project files, and vector data
```