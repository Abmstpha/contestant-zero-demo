# URL Shortener REST API

A simple URL shortener built with FastAPI and SQLite.

## Install

```bash
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

## Endpoints

### POST /shorten

Shorten a URL.

**Request:**
```json
{"url": "https://example.com"}
```

**Response:**
```json
{"short_code": "abc123", "short_url": "http://localhost:8000/abc123"}
```

### GET /{code}

Redirects (302) to the original URL. Returns 404 if the code is not found.

## Tests

```bash
pytest tests/ -v
```
