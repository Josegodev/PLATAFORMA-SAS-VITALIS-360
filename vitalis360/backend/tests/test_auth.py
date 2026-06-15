from tests.conftest import client


def test_demo_login_profiles():
    c = client()
    employee = c.post("/api/auth/demo-login", json={"profile": "employee"}).json()["user"]
    hr = c.post("/api/auth/demo-login", json={"profile": "hr"}).json()["user"]
    assert employee["name"] == "Juan"
    assert hr["name"] == "Carmen"


def test_demo_users_and_login_by_user_id():
    c = client()
    users = c.get("/api/auth/demo-users").json()["users"]
    laura = next(user for user in users if user["name"] == "Laura")

    logged = c.post("/api/auth/demo-login", json={"user_id": laura["id"]}).json()["user"]
    assert logged["name"] == "Laura"
    assert logged["team_name"] == "Operaciones"


def test_invalid_demo_profile():
    c = client()
    assert c.post("/api/auth/demo-login", json={"profile": "admin"}).status_code == 422
