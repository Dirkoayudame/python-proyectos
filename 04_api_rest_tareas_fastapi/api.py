from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = Path(__file__).with_name("tasks.db")
JWT_SECRET = os.getenv("TASKS_JWT_SECRET", "dev-change-this-secret")
JWT_ALGO = "HS256"
TOKEN_TTL_SECONDS = 60 * 60 * 12


class AuthPayload(BaseModel):
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=6, max_length=120)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    priority: Literal["Alta", "Media", "Baja"] = "Media"
    due_date: date | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    priority: Literal["Alta", "Media", "Baja"] | None = None
    status: Literal["Pendiente", "Completada"] | None = None
    due_date: date | None = None
    clear_due_date: bool = False


class TaskOut(BaseModel):
    id: int
    title: str
    description: str
    priority: str
    status: str
    due_date: date | None
    created_at: str
    updated_at: str


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 150_000)
    return f"{salt.hex()}${digest.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$")
    except ValueError:
        return False
    calculated = _hash_password(password, bytes.fromhex(salt_hex))
    return hmac.compare_digest(calculated, stored)


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("utf-8")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def _create_token(username: str) -> str:
    header = {"alg": JWT_ALGO, "typ": "JWT"}
    payload = {"sub": username, "exp": int(time.time()) + TOKEN_TTL_SECONDS}
    header_enc = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_enc = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    msg = f"{header_enc}.{payload_enc}".encode("utf-8")
    signature = hmac.new(JWT_SECRET.encode("utf-8"), msg, hashlib.sha256).digest()
    return f"{header_enc}.{payload_enc}.{_b64url_encode(signature)}"


def _decode_token(token: str) -> dict:
    try:
        header_enc, payload_enc, signature_enc = token.split(".")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token invalido") from exc

    msg = f"{header_enc}.{payload_enc}".encode("utf-8")
    expected_sig = hmac.new(JWT_SECRET.encode("utf-8"), msg, hashlib.sha256).digest()
    got_sig = _b64url_decode(signature_enc)
    if not hmac.compare_digest(expected_sig, got_sig):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Firma invalida")

    payload = json.loads(_b64url_decode(payload_enc))
    if int(payload.get("exp", 0)) < int(time.time()):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expirado")
    return payload


def _serialize_task(row: sqlite3.Row) -> TaskOut:
    due_val = row["due_date"]
    due_date = None
    if due_val:
        due_date = date.fromisoformat(due_val)

    return TaskOut(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        priority=row["priority"],
        status=row["status"],
        due_date=due_date,
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def _bootstrap_db() -> None:
    conn = _get_conn()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Media',
                status TEXT NOT NULL DEFAULT 'Pendiente',
                due_date TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


app = FastAPI(title="API REST de Tareas", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    _bootstrap_db()


def get_current_user(authorization: str = Header(default="")) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token requerido")

    token = authorization.removeprefix("Bearer ").strip()
    payload = _decode_token(token)
    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token invalido")

    conn = _get_conn()
    try:
        row = conn.execute("SELECT id, username FROM users WHERE username = ?", (username,)).fetchone()
    finally:
        conn.close()

    if not row:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no existe")

    return {"id": row["id"], "username": row["username"]}


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "tasks-api"}


@app.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: AuthPayload) -> dict:
    conn = _get_conn()
    try:
        exists = conn.execute("SELECT id FROM users WHERE username = ?", (payload.username,)).fetchone()
        if exists:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Usuario ya existe")

        conn.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (payload.username, _hash_password(payload.password), _now_iso()),
        )
        conn.commit()
    finally:
        conn.close()

    return {"message": "Usuario registrado"}


@app.post("/auth/login", response_model=TokenResponse)
def login(payload: AuthPayload) -> TokenResponse:
    conn = _get_conn()
    try:
        row = conn.execute(
            "SELECT username, password_hash FROM users WHERE username = ?",
            (payload.username,),
        ).fetchone()
    finally:
        conn.close()

    if not row or not _verify_password(payload.password, row["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales invalidas")

    return TokenResponse(access_token=_create_token(row["username"]))


@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(user: dict = Depends(get_current_user)) -> list[TaskOut]:
    conn = _get_conn()
    try:
        rows = conn.execute(
            """
            SELECT id, title, description, priority, status, due_date, created_at, updated_at
            FROM tasks
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user["id"],),
        ).fetchall()
    finally:
        conn.close()

    return [_serialize_task(row) for row in rows]


@app.post("/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, user: dict = Depends(get_current_user)) -> TaskOut:
    clean_title = payload.title.strip()
    if not clean_title:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Titulo invalido")

    now = _now_iso()
    conn = _get_conn()
    try:
        cursor = conn.execute(
            """
            INSERT INTO tasks (user_id, title, description, priority, status, due_date, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'Pendiente', ?, ?, ?)
            """,
            (
                user["id"],
                clean_title,
                payload.description.strip(),
                payload.priority,
                payload.due_date.isoformat() if payload.due_date else None,
                now,
                now,
            ),
        )
        task_id = cursor.lastrowid
        row = conn.execute(
            """
            SELECT id, title, description, priority, status, due_date, created_at, updated_at
            FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user["id"]),
        ).fetchone()
        conn.commit()
    finally:
        conn.close()

    if not row:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="No se pudo crear tarea")

    return _serialize_task(row)


@app.put("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, user: dict = Depends(get_current_user)) -> TaskOut:
    fields: list[str] = []
    values: list[object] = []

    if payload.title is not None:
        clean_title = payload.title.strip()
        if not clean_title:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Titulo invalido")
        fields.append("title = ?")
        values.append(clean_title)
    if payload.description is not None:
        fields.append("description = ?")
        values.append(payload.description.strip())
    if payload.priority is not None:
        fields.append("priority = ?")
        values.append(payload.priority)
    if payload.status is not None:
        fields.append("status = ?")
        values.append(payload.status)
    if payload.due_date is not None:
        fields.append("due_date = ?")
        values.append(payload.due_date.isoformat())
    if payload.clear_due_date:
        fields.append("due_date = ?")
        values.append(None)

    if not fields:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No hay cambios para aplicar")

    fields.append("updated_at = ?")
    values.append(_now_iso())

    conn = _get_conn()
    try:
        exists = conn.execute("SELECT id FROM tasks WHERE id = ? AND user_id = ?", (task_id, user["id"])).fetchone()
        if not exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarea no encontrada")

        values.extend([task_id, user["id"]])
        conn.execute(
            f"UPDATE tasks SET {', '.join(fields)} WHERE id = ? AND user_id = ?",
            tuple(values),
        )
        row = conn.execute(
            """
            SELECT id, title, description, priority, status, due_date, created_at, updated_at
            FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, user["id"]),
        ).fetchone()
        conn.commit()
    finally:
        conn.close()

    if not row:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="No se pudo actualizar")

    return _serialize_task(row)


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, user: dict = Depends(get_current_user)) -> None:
    conn = _get_conn()
    try:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user["id"]))
        conn.commit()
    finally:
        conn.close()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarea no encontrada")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
