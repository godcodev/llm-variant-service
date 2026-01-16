# LLM Variant Service – Test Task

This service generates multiple short marketing text variants using an LLM (OpenAI via LangChain), validates them (length, banned words, topic relevance), and persists the results in SQLite. It exposes a small REST API for generating and fetching requests.

---

## 1. Prerequisites

- Python 3.11+ (for local runs)
- [`uv`](https://docs.astral.sh/uv/) package manager installed
- OpenAI API key (`OPENAI_API_KEY`)
- (Optional) Docker, if you want to run in a container

---

## 2. Local Setup & Run

### 2.1 Clone and install dependencies

```bash
git clone <your-repo-url> llm-variant-service
cd llm-variant-service

# Initialize / sync dependencies (creates .venv managed by uv)
uv sync
```

### 2.2 Configure environment

Create a .env file in the project root:

```bash
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o-mini
LOG_LEVEL=INFO
DATABASE_URL=sqlite:///./app.db
```

> Note: OPENAI_MODEL is optional; defaults are set in code.

### 2.3 Run the API locally

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
The service will:
- Create app.db (SQLite) on first startup
- Write structured JSON logs to console and `logs/app.log`
Open:
- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

---
## 3. Running Tests

The project includes:
- Unit tests for validation logic
- Integration tests for `/generate` (LLM generation is mocked; no real API calls)
Run all tests:
```bash
uv run pytest
```
Run a specific test file (example):
```bash
uv run pytest tests/test_validator.py
```
---
## 4. Docker Usage

### 4.1 Build the image

From the project root:
```bash
docker build -t llm-variant-service .
```

### 4.2 Run the container

Use your local `.env` to inject secrets/config:
```bash
docker run --rm \
  -p 8000:8000 \
  --env-file .env \
  llm-variant-service
```

The API will be available at `http://localhost:8000`.

---
## 5. API Quickstart

### 5.1 Health
GET `/api/health`
Returns a simple JSON liveness response.

```bash
curl http://localhost:8000/api/health
```

### 5.2 Generate variants

POST `/api/generate`
Request body example:

```json
{
  "topic": "Sleep Support Gummies",
  "context": "Audience: adults with mild sleep issues, wellness brand.",
  "tone": "calm and trustworthy",
  "num_variants": 3
}
```

Example call:
```bash
curl -X POST "http://localhost:8000/api/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Sleep Support Gummies",
    "context": "Audience: adults with mild sleep issues, wellness brand.",
    "tone": "calm and trustworthy",
    "num_variants": 3
  }'
```

The response includes:
- `request_id`
- `variants[]` with `id`, `text`, `status` (`passed`/`failed`), and `rejection_reason`
- `summary` with `total`, `passed`, `failed`
- `generated_at` timestamp

### 5.3 Fetch a previous request

GET `/api/requests/{request_id}`

```bash
curl "http://localhost:8000/api/requests/req-<your-id-here>"
```

Returns the same structure as /api/generate, loaded from SQLite.

---
