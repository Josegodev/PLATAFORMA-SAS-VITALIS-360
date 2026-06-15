from app.database import audit_event, utcnow


def calculate_wbs(energy, stress, mood):
    return round(((energy + (6 - stress) + mood) / 15) * 100)


def has_fatigue_alert(stress, wbs):
    return stress >= 4 or wbs < 45


def chatbot_reply(message):
    text = message.lower()
    if any(word in text for word in ["estres", "estrés", "agotado", "agotada", "ansiedad"]):
        return "Siento que estes pasando por eso. Te sugiero una pausa breve, respiracion guiada y considerar apoyo EAP si se mantiene."
    if any(word in text for word in ["cita", "ayuda", "psicologo", "psicólogo", "eap"]):
        return "Puedo ayudarte a solicitar una derivacion EAP confidencial desde el panel."
    return "Gracias por contarlo. Para el MVP puedo orientarte con bienestar, estres y acceso a EAP."


def user_by_id(db, user_id):
    return db.execute("SELECT users.*, teams.name AS team_name FROM users LEFT JOIN teams ON teams.id = users.team_id WHERE users.id = ?", (user_id,)).fetchone()


def submit_survey(db, payload):
    user = user_by_id(db, payload.user_id)
    if not user:
        return None
    created_at = utcnow()
    cur = db.execute(
        "INSERT INTO survey_responses (user_id, energy, stress, mood, created_at) VALUES (?, ?, ?, ?, ?)",
        (payload.user_id, payload.energy, payload.stress, payload.mood, created_at),
    )
    survey_id = cur.lastrowid
    wbs = calculate_wbs(payload.energy, payload.stress, payload.mood)
    alert = has_fatigue_alert(payload.stress, wbs)
    cur = db.execute(
        "INSERT INTO wellbeing_snapshots (user_id, survey_response_id, wbs, fatigue_alert, created_at) VALUES (?, ?, ?, ?, ?)",
        (payload.user_id, survey_id, wbs, int(alert), created_at),
    )
    snapshot_id = cur.lastrowid
    audit_event(db, "SURVEY_SUBMITTED", user, "survey_response", survey_id, {"energy": payload.energy, "stress": payload.stress, "mood": payload.mood})
    audit_event(db, "WBS_RECALCULATED", user, "wellbeing_snapshot", snapshot_id, {"wbs": wbs, "fatigue_alert": alert})
    return {"survey_id": survey_id, "wbs": wbs, "fatigue_alert": alert}


def hr_dashboard(db, actor):
    rows = db.execute(
        """
        SELECT teams.name AS team_name,
               COUNT(DISTINCT users.id) AS employees,
               COUNT(survey_responses.id) AS responses,
               ROUND(AVG(wellbeing_snapshots.wbs), 1) AS average_wbs,
               ROUND(AVG(survey_responses.stress), 1) AS average_stress,
               SUM(wellbeing_snapshots.fatigue_alert) AS fatigue_alerts
        FROM teams
        LEFT JOIN users ON users.team_id = teams.id AND users.role = 'employee'
        LEFT JOIN survey_responses ON survey_responses.user_id = users.id
        LEFT JOIN wellbeing_snapshots ON wellbeing_snapshots.survey_response_id = survey_responses.id
        GROUP BY teams.id
        ORDER BY teams.name
        """
    ).fetchall()
    referrals = db.execute("SELECT COUNT(*) AS count FROM referrals").fetchone()["count"]
    audit_event(db, "DASHBOARD_VIEWED", actor, "dashboard", "hr", {})
    return {"teams": rows, "eap_referrals": referrals}


def send_chat_message(db, payload):
    user = user_by_id(db, payload.user_id)
    if not user:
        return None
    session = db.execute("SELECT id FROM chat_sessions WHERE user_id = ? ORDER BY id DESC LIMIT 1", (payload.user_id,)).fetchone()
    if not session:
        cur = db.execute("INSERT INTO chat_sessions (user_id, created_at) VALUES (?, ?)", (payload.user_id, utcnow()))
        session_id = cur.lastrowid
    else:
        session_id = session["id"]
    db.execute("INSERT INTO chat_messages (session_id, sender, message, created_at) VALUES (?, 'user', ?, ?)", (session_id, payload.message, utcnow()))
    audit_event(db, "CHAT_MESSAGE_RECEIVED", user, "chat_session", session_id, {})
    reply = chatbot_reply(payload.message)
    db.execute("INSERT INTO chat_messages (session_id, sender, message, created_at) VALUES (?, 'bot', ?, ?)", (session_id, reply, utcnow()))
    audit_event(db, "CHATBOT_REPLY_SENT", user, "chat_session", session_id, {})
    return {"session_id": session_id, "reply": reply}


def create_referral(db, payload):
    user = user_by_id(db, payload.user_id)
    if not user:
        return None
    cur = db.execute(
        "INSERT INTO referrals (user_id, reason, status, created_at) VALUES (?, ?, 'requested', ?)",
        (payload.user_id, payload.reason, utcnow()),
    )
    referral_id = cur.lastrowid
    audit_event(db, "EAP_REFERRAL_REQUESTED", user, "referral", referral_id, {"reason": payload.reason})
    return {"referral_id": referral_id, "status": "requested"}
