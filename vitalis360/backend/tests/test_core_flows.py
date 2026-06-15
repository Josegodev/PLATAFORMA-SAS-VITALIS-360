from tests.conftest import client


def login(c, profile):
    return c.post("/api/auth/demo-login", json={"profile": profile}).json()["user"]


def test_survey_wbs_alert_and_audit():
    c = client()
    user = login(c, "employee")
    result = c.post("/api/surveys/weekly", json={"user_id": user["id"], "energy": 2, "stress": 5, "mood": 2}).json()
    assert result["wbs"] == 33
    assert result["fatigue_alert"] is True

    hr = login(c, "hr")
    events = c.get(f"/api/audit?user_id={hr['id']}").json()["events"]
    event_types = {event["event_type"] for event in events}
    assert "SURVEY_SUBMITTED" in event_types
    assert "WBS_RECALCULATED" in event_types


def test_dashboard_is_aggregated_without_private_chat():
    c = client()
    employee = login(c, "employee")
    hr = login(c, "hr")
    c.post("/api/chat/message", json={"user_id": employee["id"], "message": "Estoy con mucho estres"})
    dashboard = c.get(f"/api/dashboard/hr?user_id={hr['id']}").json()
    assert "teams" in dashboard
    assert "Estoy con mucho estres" not in str(dashboard)


def test_chat_and_referral():
    c = client()
    user = login(c, "employee")
    chat = c.post("/api/chat/message", json={"user_id": user["id"], "message": "Necesito ayuda EAP"}).json()
    referral = c.post("/api/eap/referrals", json={"user_id": user["id"], "reason": "Solicito apoyo"}).json()
    assert "EAP" in chat["reply"]
    assert referral["status"] == "requested"
