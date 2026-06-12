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
