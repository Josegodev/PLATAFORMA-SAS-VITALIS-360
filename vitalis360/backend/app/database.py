import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from app.config import DB_PATH


def utcnow():
    return datetime.now(timezone.utc).isoformat()


def dict_factory(cursor, row):
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}


@contextmanager
def get_db():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('employee', 'hr')),
                team_id INTEGER,
                FOREIGN KEY(team_id) REFERENCES teams(id)
            );
            CREATE TABLE IF NOT EXISTS survey_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                energy INTEGER NOT NULL,
                stress INTEGER NOT NULL,
                mood INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS wellbeing_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                survey_response_id INTEGER NOT NULL,
                wbs INTEGER NOT NULL,
                fatigue_alert INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(survey_response_id) REFERENCES survey_responses(id)
            );
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                sender TEXT NOT NULL CHECK(sender IN ('user', 'bot')),
                message TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(session_id) REFERENCES chat_sessions(id)
            );
            CREATE TABLE IF NOT EXISTS referrals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                request_id TEXT,
                actor_user_id INTEGER,
                actor_role TEXT,
                event_type TEXT NOT NULL,
                entity_type TEXT,
                entity_id TEXT,
                metadata_json TEXT NOT NULL
            );
            """
        )
        seed(db)


def seed(db):
    if db.execute("SELECT COUNT(*) AS count FROM users").fetchone()["count"]:
        return
    for team in ["Operaciones", "Comercial", "Tecnologia"]:
        db.execute("INSERT INTO teams (name) VALUES (?)", (team,))
    operaciones = db.execute("SELECT id FROM teams WHERE name = ?", ("Operaciones",)).fetchone()["id"]
    comercial = db.execute("SELECT id FROM teams WHERE name = ?", ("Comercial",)).fetchone()["id"]
    tecnologia = db.execute("SELECT id FROM teams WHERE name = ?", ("Tecnologia",)).fetchone()["id"]

    employees = [
        ("Juan", operaciones),
        ("Laura", operaciones),
        ("Miguel", operaciones),
        ("Sofia", operaciones),
        ("Andres", comercial),
        ("Valeria", comercial),
        ("Diego", comercial),
        ("Camila", tecnologia),
        ("Mateo", tecnologia),
        ("Lucia", tecnologia),
    ]
    for name, team_id in employees:
        db.execute("INSERT INTO users (name, role, team_id) VALUES (?, ?, ?)", (name, "employee", team_id))

    db.execute("INSERT INTO users (name, role, team_id) VALUES (?, ?, ?)", ("Carmen", "hr", comercial))


def audit_event(db, event_type, actor=None, entity_type=None, entity_id=None, metadata=None, request_id=None):
    actor = actor or {}
    db.execute(
        """
        INSERT INTO audit_logs
        (timestamp, request_id, actor_user_id, actor_role, event_type, entity_type, entity_id, metadata_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            utcnow(),
            request_id,
            actor.get("id"),
            actor.get("role"),
            event_type,
            entity_type,
            str(entity_id) if entity_id is not None else None,
            json.dumps(metadata or {}),
        ),
    )
