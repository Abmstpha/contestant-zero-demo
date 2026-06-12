"""URL Shortener REST API — FastAPI + SQLite."""

import sqlite3
import hashlib
import time
import os
from contextlib import asynccontextmanager, contextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, field_validator

DB_PATH = os.environ.get("DB_PATH", "urls.db")


@asynccontextmanager
async def lifespan(application: FastAPI):
    _init_db()
    yield


app = FastAPI(title="URL Shortener", version="1.0.0", lifespan=lifespan)


# ── Database ──────────────────────────────────────────────────────────────────

def _init_db(path: str = DB_PATH) -> None:
    with sqlite3.connect(path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                code     TEXT PRIMARY KEY,
                long_url TEXT NOT NULL,
                created  INTEGER NOT NULL
            )
            """
        )
        conn.commit()


@contextmanager
def _db(path: str = DB_PATH):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _generate_code(url: str) -> str:
    """6-character alphanumeric code derived from URL + timestamp."""
    raw = f"{url}{time.time_ns()}".encode()
    return hashlib.sha256(raw).hexdigest()[:6]


def _insert_url(long_url: str, path: str = DB_PATH) -> str:
    """Insert URL, returning its short code (retries on collision)."""
    for _ in range(5):
        code = _generate_code(long_url)
        try:
            with _db(path) as conn:
                conn.execute(
                    "INSERT INTO urls (code, long_url, created) VALUES (?, ?, ?)",
                    (code, long_url, int(time.time())),
                )
            return code
        except sqlite3.IntegrityError:
            continue
    raise RuntimeError("Could not generate a unique code after 5 attempts")


def _lookup_url(code: str, path: str = DB_PATH) -> str | None:
    with _db(path) as conn:
        row = conn.execute(
            "SELECT long_url FROM urls WHERE code = ?", (code,)
        ).fetchone()
    return row["long_url"] if row else None


# ── Schemas ───────────────────────────────────────────────────────────────────

class ShortenRequest(BaseModel):
    url: str

    @field_validator("url")
    @classmethod
    def must_be_http(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("url must not be empty")
        if not (v.startswith("http://") or v.startswith("https://")):
            raise ValueError("url must start with http:// or https://")
        return v


class ShortenResponse(BaseModel):
    code: str
    short_url: str


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.post("/shorten", response_model=ShortenResponse, status_code=201)
def shorten(body: ShortenRequest, request: Request):
    """Shorten a URL. Returns the short code and full short URL."""
    code = _insert_url(body.url)
    base = str(request.base_url).rstrip("/")
    return ShortenResponse(code=code, short_url=f"{base}/{code}")


@app.get("/{code}")
def redirect(code: str):
    """Redirect short code to the original URL (301)."""
    if len(code) != 6 or not code.isalnum():
        raise HTTPException(status_code=422, detail="Invalid code format")
    long_url = _lookup_url(code)
    if long_url is None:
        raise HTTPException(status_code=404, detail=f"Code '{code}' not found")
    return RedirectResponse(url=long_url, status_code=301)
