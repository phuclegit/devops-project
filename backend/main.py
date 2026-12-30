import os
from contextlib import asynccontextmanager

import psycopg
import redis
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://app:app@localhost:5432/appdb")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")


def get_db():
    return psycopg.connect(DATABASE_URL, autocommit=True)


def get_cache():
    return redis.Redis.from_url(REDIS_URL, decode_responses=True)


class NoteIn(BaseModel):
    text: str


@asynccontextmanager
async def lifespan(_app):
    # Đơn giản cho bài học; ứng dụng thật nên dùng công cụ migration.
    try:
        with get_db() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS notes ("
                "id SERIAL PRIMARY KEY, text TEXT NOT NULL, "
                "created_at TIMESTAMPTZ DEFAULT now())"
            )
    except psycopg.Error as exc:  # DB chưa sẵn sàng: app vẫn lên, /ready báo lỗi
        print(f"startup: cannot reach database yet: {exc}", flush=True)
    yield


app = FastAPI(title="devops-demo-api", lifespan=lifespan)


@app.get("/health")
def health():
    """App còn sống (không kiểm tra database)."""
    return {"status": "ok"}


@app.get("/ready")
def ready():
    """App sẵn sàng nhận traffic: database và cache trả lời."""
    try:
        with get_db() as conn:
            conn.execute("SELECT 1")
        get_cache().ping()
    except (psycopg.Error, redis.RedisError) as exc:
        raise HTTPException(status_code=503, detail=f"not ready: {exc}")
    return {"status": "ready"}


@app.get("/notes")
def list_notes():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, text FROM notes ORDER BY id DESC LIMIT 20"
        ).fetchall()
    return [{"id": r[0], "text": r[1]} for r in rows]


@app.post("/notes", status_code=201)
def add_note(note: NoteIn):
    text = note.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="text is empty")
    with get_db() as conn:
        row = conn.execute(
            "INSERT INTO notes (text) VALUES (%s) RETURNING id", (text,)
        ).fetchone()
    return {"id": row[0], "text": text}


@app.get("/visits")
def visits():
    """Đếm lượt truy cập bằng Redis."""
    return {"visits": get_cache().incr("visits")}
