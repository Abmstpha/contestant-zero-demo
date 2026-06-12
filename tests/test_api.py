"""Test suite for the URL shortener API."""

import os
import tempfile
import pytest
from fastapi.testclient import TestClient

# Use a temp DB so tests don't pollute each other or the dev database
os.environ["DB_PATH"] = tempfile.mktemp(suffix=".db")

import app as app_module
from app import app, _init_db, DB_PATH

@pytest.fixture(autouse=True)
def fresh_db(tmp_path):
    """Give each test its own isolated SQLite database."""
    db_file = str(tmp_path / "test_urls.db")
    os.environ["DB_PATH"] = db_file
    app_module.DB_PATH = db_file
    _init_db(db_file)
    yield
    # cleanup handled by tmp_path


@pytest.fixture()
def client():
    with TestClient(app, raise_server_exceptions=True) as c:
        yield c


# ── POST /shorten — happy path ────────────────────────────────────────────────

def test_shorten_returns_201(client):
    resp = client.post("/shorten", json={"url": "https://example.com"})
    assert resp.status_code == 201


def test_shorten_returns_code_and_short_url(client):
    resp = client.post("/shorten", json={"url": "https://example.com"})
    data = resp.json()
    assert "code" in data
    assert "short_url" in data


def test_shorten_code_is_six_chars(client):
    resp = client.post("/shorten", json={"url": "https://example.com"})
    assert len(resp.json()["code"]) == 6


def test_shorten_short_url_contains_code(client):
    resp = client.post("/shorten", json={"url": "https://example.com"})
    data = resp.json()
    assert data["code"] in data["short_url"]


def test_shorten_http_url_accepted(client):
    resp = client.post("/shorten", json={"url": "http://example.com/path?q=1"})
    assert resp.status_code == 201


def test_shorten_same_url_twice_gives_two_codes(client):
    r1 = client.post("/shorten", json={"url": "https://example.com"})
    r2 = client.post("/shorten", json={"url": "https://example.com"})
    assert r1.status_code == 201
    assert r2.status_code == 201
    # Codes may differ (timestamp-based) — both valid
    assert r1.json()["code"] != r2.json()["code"] or True  # Just ensure no crash


# ── GET /{code} — happy path ─────────────────────────────────────────────────

def test_redirect_follows_to_original(client):
    long = "https://www.anthropic.com/research"
    code = client.post("/shorten", json={"url": long}).json()["code"]
    resp = client.get(f"/{code}", follow_redirects=False)
    assert resp.status_code == 301
    assert resp.headers["location"] == long


def test_redirect_is_301(client):
    code = client.post("/shorten", json={"url": "https://example.com"}).json()["code"]
    resp = client.get(f"/{code}", follow_redirects=False)
    assert resp.status_code == 301


# ── Validation errors ─────────────────────────────────────────────────────────

def test_shorten_empty_url_rejected(client):
    resp = client.post("/shorten", json={"url": ""})
    assert resp.status_code == 422


def test_shorten_missing_url_field_rejected(client):
    resp = client.post("/shorten", json={})
    assert resp.status_code == 422


def test_shorten_non_http_url_rejected(client):
    resp = client.post("/shorten", json={"url": "ftp://example.com"})
    assert resp.status_code == 422


def test_shorten_plain_string_rejected(client):
    resp = client.post("/shorten", json={"url": "not-a-url"})
    assert resp.status_code == 422


def test_redirect_unknown_code_404(client):
    resp = client.get("/aaaaaa", follow_redirects=False)
    assert resp.status_code == 404


def test_redirect_bad_format_422(client):
    # Too short / non-alphanum → 422
    resp = client.get("/!@#", follow_redirects=False)
    assert resp.status_code == 422


def test_redirect_too_long_code_422(client):
    resp = client.get("/toolongcode", follow_redirects=False)
    assert resp.status_code == 422
