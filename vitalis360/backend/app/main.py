import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS
from app.database import audit_event, get_db, init_db
from app.schemas import ChatRequest, DemoLoginRequest, ReferralRequest, SurveyRequest
from app.services import create_referral, hr_dashboard, send_chat_message, submit_survey, user_by_id


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Vitalis 360 MVP", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_audit(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    if not request.url.path.startswith("/docs") and not request.url.path.startswith("/openapi"):
        with get_db() as db:
            audit_event(db, "HTTP_REQUEST", None, "http", request.url.path, {"method": request.method, "status_code": response.status_code, "latency_ms": latency_ms}, request_id)
    return response


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/readyz")
def readyz():
    with get_db() as db:
        db.execute("SELECT 1").fetchone()
    return {"status": "ready"}


@app.get("/metrics")
def metrics():
    with get_db() as db:
        users = db.execute("SELECT COUNT(*) AS count FROM users").fetchone()["count"]
        surveys = db.execute("SELECT COUNT(*) AS count FROM survey_responses").fetchone()["count"]
        referrals = db.execute("SELECT COUNT(*) AS count FROM referrals").fetchone()["count"]
    return {"users": users, "surveys": surveys, "referrals": referrals}


@app.post("/api/auth/demo-login")
def demo_login(payload: DemoLoginRequest):
    with get_db() as db:
        if payload.user_id is not None:
            user = db.execute("SELECT users.*, teams.name AS team_name FROM users LEFT JOIN teams ON teams.id = users.team_id WHERE users.id = ?", (payload.user_id,)).fetchone()
        else:
            user = db.execute("SELECT users.*, teams.name AS team_name FROM users LEFT JOIN teams ON teams.id = users.team_id WHERE users.role = ? ORDER BY users.id LIMIT 1", (payload.profile,)).fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="Demo profile not found")
        audit_event(db, "LOGIN_DEMO", user, "user", user["id"], {"profile": payload.profile, "user_id": payload.user_id})
        return {"user": user}


@app.get("/api/auth/demo-users")
def demo_users():
    with get_db() as db:
        users = db.execute(
            """
            SELECT users.id, users.name, users.role, users.team_id, teams.name AS team_name
            FROM users
            LEFT JOIN teams ON teams.id = users.team_id
            ORDER BY users.role, teams.name, users.id
            """
        ).fetchall()
        return {"users": users}


@app.post("/api/surveys/weekly")
def weekly_survey(payload: SurveyRequest):
    with get_db() as db:
        result = submit_survey(db, payload)
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        return result


@app.get("/api/dashboard/hr")
def dashboard_hr(user_id: int):
    with get_db() as db:
        actor = user_by_id(db, user_id)
        if not actor or actor["role"] != "hr":
            raise HTTPException(status_code=403, detail="HR role required")
        return hr_dashboard(db, actor)


@app.post("/api/chat/message")
def chat_message(payload: ChatRequest):
    with get_db() as db:
        result = send_chat_message(db, payload)
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        return result


@app.post("/api/eap/referrals")
def eap_referral(payload: ReferralRequest):
    with get_db() as db:
        result = create_referral(db, payload)
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        return result


@app.get("/api/audit")
def audit(user_id: int, event_type: str | None = None):
    with get_db() as db:
        actor = user_by_id(db, user_id)
        if not actor or actor["role"] != "hr":
            raise HTTPException(status_code=403, detail="HR role required")
        audit_event(db, "AUDIT_LOG_VIEWED", actor, "audit", "logs", {"filter": event_type})
        if event_type:
            rows = db.execute("SELECT * FROM audit_logs WHERE event_type = ? ORDER BY id DESC LIMIT 100", (event_type,)).fetchall()
        else:
            rows = db.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT 100").fetchall()
        return {"events": rows}
