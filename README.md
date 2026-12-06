# Study Assistant

A study assistant for the Faculty of Information Technology (CSC10014 course project): users ask about fees, offices and
the student handbook; it answers with rules, retrieval from the documents and an (optional) language model, always with
sources, and says "I don't know" when it cannot answer.

Browser -> Streamlit UI (`ui/`) -> FastAPI (`src/assistant_api/`) -> assistant (`src/assistant_core/`) -> data / retrieval / AI / tools.

## Run the Study Assistant (step by step)

### 0. What you need
- **Python 3.12** (check with `python --version`) and **Git**.
- **Docker Desktop** only for step 4 (optional). Everything else works offline: the default AI model is a built-in stub, so
  **no API key and no internet** are needed.

### 1. Download and set up (once)
Open a terminal in the project folder (the one that contains `ui`, `src`, `tests`).

| Step | PowerShell (Windows) | cmd (Windows) | Git Bash / macOS / Linux |
|---|---|---|---|
| create the environment | `python -m venv .venv` | `python -m venv .venv` | `python -m venv .venv` |
| activate it | `.venv\Scripts\Activate.ps1` | `.venv\Scripts\activate` | `source .venv/Scripts/activate` (Linux/macOS: `source .venv/bin/activate`) |
| install | `pip install -r requirements.txt` | same | same |
| install the project | `pip install -e .` | same | same |
| create your settings | `copy .env.example .env` | `copy .env.example .env` | `cp .env.example .env` |

The prompt must start with `(.venv)`. If PowerShell says "running scripts is disabled", run
`Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` once and activate again.
`.env` holds your settings and secrets; it is never committed.

### 2. Check that everything works
```
ruff check .                      # lint: expect "All checks passed!"
pytest -q                         # all tests: expect "passed", no "failed"
python redteam/run_redteam.py     # security cases: expect "Cases: 12 - passed: 12"
python eval/compare_paths.py      # compares the three answer paths (deterministic, retrieval, llm)
python scripts/check_lab9.py      # Docker + CI files: expect "0 to fix"
```

### 3. Run the assistant (two terminals, no Docker)
Both terminals must be in the project folder with `.venv` activated.

**Terminal 1 - the API (backend):**
```
uvicorn assistant_api.main:create_app --factory
```
Check it: open http://127.0.0.1:8000/health (should show `{"status":"ok",...}`) and http://127.0.0.1:8000/docs.

**Terminal 2 - the web UI:**
```
streamlit run ui/app.py
```
A browser tab opens at http://localhost:8501. Try:
- "Can I register my thesis with 118 credits?" -> answer with `Sources: H26#5.3`
- "tuition for 18 credits and 2 retake" -> 9,450,000 VND (computed by code, never by the model)
- "what is the capital of France" -> "I don't know" with the Training Office as the next step
- the thumbs up/down buttons send feedback to the API.

Stop each server with `Ctrl+C`. If `streamlit` is not recognised, run `python -m streamlit run ui/app.py`.
If the API uses another address: set `ASSISTANT_API_URL` before starting the UI
(PowerShell: `$env:ASSISTANT_API_URL="http://127.0.0.1:8001"`; cmd: `set ASSISTANT_API_URL=...`; bash: `export ASSISTANT_API_URL=...`).

Quick test without the UI (command line, answers in the terminal):
```
python -m assistant_core "I lost my student card"
```

### 4. Run everything in Docker (alternative to step 3)
```
copy .env.example .env            # (Git Bash: cp)  - required, compose reads this file
docker compose up --build         # first build takes a few minutes
docker compose ps                 # the api service must be "healthy"
```
UI: http://localhost:8501, API docs: http://localhost:8000/docs. The database lives in the volume `assistant-data`, so the
data survives `docker compose down`; `docker compose down -v` deletes it. Logs: `docker compose logs -f api`.
To run only the API image: `docker build -t study-assistant-api:0.9 .` then
`docker run --rm -p 8000:8000 --env-file .env study-assistant-api:0.9`.

### 5. Common problems
| Problem | What to do |
|---|---|
| `streamlit` / `uvicorn` / `pytest` not recognised | the environment is not active: run the activate command of step 1 |
| `ModuleNotFoundError: assistant_core` | activate `.venv`, then `pip install -e .` |
| `ModuleNotFoundError: ui` | run `streamlit run ui/app.py` from the project folder |
| red box "backend is not reachable" in the UI | start the API (terminal 1) and check http://127.0.0.1:8000/health |
| port 8000 or 8501 already in use | stop the other program or add `--port 8001` (and set `ASSISTANT_API_URL`) |
| `docker compose` says `.env` not found | create it: `copy .env.example .env` |
| every question says "I don't know" | `RETRIEVAL_MIN_SCORE` in `.env` is too high; keep `2.0` |
| `ruff` reports an error in CI | run `ruff check . --fix`, then `ruff check .` |

### Project map
| Folder | Contents |
|---|---|
| `src/assistant_core/` | rules, router, guardrails (`guard.py`), retrieval, LLM adapter, fee tool |
| `src/assistant_api/` | FastAPI app, database access, rate limit |
| `ui/` | Streamlit page (`app.py`), helpers (`logic.py`), HTTP client (`api_client.py`) |
| `data/kb/` | the knowledge base (Markdown documents) |
| `tests/`, `redteam/`, `eval/` | tests, security cases, answer-path comparison |
| `Dockerfile`, `Dockerfile.ui`, `compose.yaml`, `.github/workflows/ci.yml` | containers and CI |
| `docs/` | runbook, architecture, lab reports (`lab08/`, `lab09/`) |

## API contract (v1)
| Method | Path | Body | Success | Errors |
|---|---|---|---|---|
| GET | `/health` | — | 200 `{"status":"ok","version":...}` | — |
| POST | `/v1/chat` | `{"message": str 1–2000, "session_id": str}` | 200 `{answer, intent, sources[], degraded, request_id}` | 422 invalid, 429 rate limit |
| POST | `/v1/feedback` | `{"request_id": str, "rating": -1/0/1, "comment"?: str ≤500}` | 201 feedback with `id`, `created_at` | 422 |
| GET | `/v1/feedback` | header `X-API-Key` | 200 list | 401 |
| GET | `/v1/stats/intents` | header `X-API-Key` | 200 `[{intent, requests, avg_latency_ms, unresolved}]` | 401 |
| GET | `/v1/weather` | — | 200 `{temperature_c, wind_kmh, description, observed_at, stale}` | 503 upstream down |

All errors use one shape: `{"error": {"code": "...", "message": "..."}}`.

## Database (Lab 5)
```
python scripts/migrate.py assistant.db      # apply sql/migrations in order
python scripts/seed.py assistant.db 300     # synthetic data only
sqlite3 assistant.db < sql/queries.sql      # the five queries + product questions
```
New endpoint: `GET /v1/stats/intents` (header `X-API-Key`). `POST /v1/feedback` now returns 404 for an unknown `request_id`.

## AI services (Lab 6)
Knowledge base: `data/kb/*.md` (chunked by heading). Prompt: `src/assistant_core/prompts/answer_v1.txt`.
```
LLM_PROVIDER=stub python -m assistant_core "I lost my student card"      # offline
LLM_PROVIDER=ollama LLM_MODEL=llama3.2 python -m assistant_core "..."     # local model (ollama pull llama3.2)
python eval/compare_paths.py                                              # deterministic vs retrieval vs LLM
```
`/v1/chat` responses now include `path` (deterministic | retrieval | llm | tool | abstain), `escalate` and `confidence`.

## User interface (Lab 7)
Start the API first, then in a second terminal:
```
streamlit run ui/app.py            # opens http://localhost:8501
```
The UI talks to the backend only through HTTP (`ui/api_client.py`). Set `ASSISTANT_API_URL` if the API is not on port 8000.

## Security & red teaming (Lab 8)
```
python redteam/run_redteam.py            # writes redteam/report.md
pytest -q tests/test_security.py         # regression suite for security failures
pytest -q tests/test_my_regressions.py   # regression tests for our own failures (UI, fees, injection, privacy)
python redteam/run_redteam.py redteam/cases_for_team02.jsonl   # cases exchanged with a partner team
```
Failure catalogue, bug reports and red-team minutes: `docs/lab08/`.

## Containers & CI (Lab 9)
```
copy .env.example .env            # first time only (cp on Git Bash)
docker compose up --build        # API :8000 + UI :8501, database on a volume
python scripts/check_lab9.py     # self-check of Dockerfile, compose and CI files
```
CI: `.github/workflows/ci.yml` runs lint, tests, red-team and evaluation on every PR, then builds the images.
Operations: see `docs/runbook.md`.

## Tests
```
pytest -q                          # unit + API tests (external API mocked)
bash api-tests/curl_tests.sh       # manual tests against a running server
```
Postman / Bruno: import `api-tests/study-assistant.postman_collection.json`.
