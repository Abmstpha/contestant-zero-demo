import os
import random
import string

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from sqlalchemy import create_engine, Column, String, Integer, func
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./urls.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class URLRecord(Base):
    __tablename__ = "urls"
    short_code = Column(String, primary_key=True, index=True)
    original_url = Column(String, nullable=False)
    redirect_count = Column(Integer, default=0, nullable=False)


Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_code: str
    short_url: str


class StatsResponse(BaseModel):
    total_links: int
    total_redirects: int


@app.post("/shorten", response_model=ShortenResponse)
def shorten_url(payload: ShortenRequest, db: Session = Depends(get_db)):
    code = generate_code()
    while db.query(URLRecord).filter(URLRecord.short_code == code).first():
        code = generate_code()
    record = URLRecord(short_code=code, original_url=str(payload.url), redirect_count=0)
    db.add(record)
    db.commit()
    return ShortenResponse(
        short_code=code,
        short_url=f"http://localhost:8000/{code}",
    )


@app.get("/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)):
    total_links = db.query(func.count(URLRecord.short_code)).scalar() or 0
    total_redirects = db.query(func.sum(URLRecord.redirect_count)).scalar() or 0
    return StatsResponse(total_links=total_links, total_redirects=total_redirects)


@app.get("/{code}")
def redirect(code: str, db: Session = Depends(get_db)):
    record = db.query(URLRecord).filter(URLRecord.short_code == code).first()
    if not record:
        raise HTTPException(status_code=404, detail="Short URL not found")
    record.redirect_count = (record.redirect_count or 0) + 1
    db.commit()
    return RedirectResponse(url=record.original_url, status_code=302)
