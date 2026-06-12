# contestant-zero-demo — URL Shortener

A production-quality URL shortener REST API built with **FastAPI** and **SQLite**.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/shorten` | Shorten a URL → `{"code": "ab12cd", "short_url": "http://…/ab12cd"}` |
| `GET`  | `/{code}`  | 301 redirect to the original URL |

### POST /shorten

```bash
curl -X POST http://localhost:8000/shorten \
     -H "Content-Type: application/json" \
     -d '{"url": "https://www.anthropic.com"}'
# → {"code":"a3f9b2","short_url":"http://localhost:8000/a3f9b2"}
```

Validation rules:
- `url` is required and must start with `http://` or `https://`
- Empty or non-HTTP URLs → `422 Unprocessable Entity`

### GET /{code}

```bash
curl -L http://localhost:8000/a3f9b2
# follows the 301 redirect to https://www.anthropic.com
```

- Unknown code → `404 Not Found`
- Malformed code (not 6 alphanumeric chars) → `422 Unprocessable Entity`

## Run locally

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the server
uvicorn app:app --reload

# Server listens on http://localhost:8000
# Interactive docs at http://localhost:8000/docs
```

## Run the tests

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run the full test suite (15 tests)
pytest tests/ -v
```

Expected output (verified in CI and locally):

```
15 passed in ~0.6s
```

Coverage:
```bash
pytest tests/ --cov=app --cov-report=term-missing
```

## Storage

URLs are stored in a local SQLite file (`urls.db` by default).  
Set the `DB_PATH` environment variable to use a different path:

```bash
DB_PATH=/tmp/myurls.db uvicorn app:app
```

## CI

GitHub Actions runs the full test suite on every push and pull request.  
See [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## Architecture

```
app.py          — FastAPI application (endpoints, validation, DB helpers)
tests/
  test_api.py   — 15 pytest tests (happy path + validation errors)
requirements.txt     — runtime deps
requirements-dev.txt — test/dev deps
.github/workflows/ci.yml — GitHub Actions CI
```
