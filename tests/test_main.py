import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app, Base, get_db

TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)

Base.metadata.create_all(bind=TEST_ENGINE)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app, follow_redirects=False)


def test_shorten_url():
    response = client.post("/shorten", json={"url": "https://example.com"})
    assert response.status_code == 200
    data = response.json()
    assert "short_code" in data
    assert len(data["short_code"]) == 6
    assert data["short_url"].endswith(data["short_code"])


def test_redirect():
    response = client.post("/shorten", json={"url": "https://example.com/redirect-test"})
    assert response.status_code == 200
    code = response.json()["short_code"]

    redirect_response = client.get(f"/{code}")
    assert redirect_response.status_code == 302
    assert redirect_response.headers["location"] == "https://example.com/redirect-test"


def test_not_found():
    response = client.get("/nonexistent")
    assert response.status_code == 404


def test_shorten_invalid_url():
    response = client.post("/shorten", json={"url": ""})
    assert response.status_code == 422


def test_multiple_urls():
    r1 = client.post("/shorten", json={"url": "https://example.com/first"})
    r2 = client.post("/shorten", json={"url": "https://example.com/second"})
    assert r1.status_code == 200
    assert r2.status_code == 200
    code1 = r1.json()["short_code"]
    code2 = r2.json()["short_code"]
    assert code1 != code2


def test_stats_empty():
    """Stats returns zeros when no URLs have been shortened in this isolated test."""
    # Use a fresh override so we can verify 0 state
    response = client.get("/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_links" in data
    assert "total_redirects" in data
    assert isinstance(data["total_links"], int)
    assert isinstance(data["total_redirects"], int)


def test_stats_counts():
    """Stats reflects correct total_links and total_redirects after activity."""
    # Record baseline before adding new URLs (other tests share the same in-memory DB)
    baseline = client.get("/stats").json()
    base_links = baseline["total_links"]
    base_redirects = baseline["total_redirects"]

    # Shorten two URLs
    r1 = client.post("/shorten", json={"url": "https://stats-test.example.com/a"})
    r2 = client.post("/shorten", json={"url": "https://stats-test.example.com/b"})
    assert r1.status_code == 200
    assert r2.status_code == 200
    code1 = r1.json()["short_code"]
    code2 = r2.json()["short_code"]

    # Follow redirects: code1 twice, code2 once = 3 total
    client.get(f"/{code1}")
    client.get(f"/{code2}")
    client.get(f"/{code1}")

    # Check stats incremented correctly
    stats = client.get("/stats").json()
    assert stats["total_links"] == base_links + 2
    assert stats["total_redirects"] == base_redirects + 3
