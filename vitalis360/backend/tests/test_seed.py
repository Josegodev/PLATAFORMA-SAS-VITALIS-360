from tests.conftest import client


def test_seed_creates_demo_population():
    c = client()

    metrics = c.get("/metrics").json()
    assert metrics["users"] == 11

    hr = c.post("/api/auth/demo-login", json={"profile": "hr"}).json()["user"]
    dashboard = c.get(f"/api/dashboard/hr?user_id={hr['id']}").json()

    employees_by_team = {team["team_name"]: team["employees"] for team in dashboard["teams"]}
    assert employees_by_team == {
        "Comercial": 3,
        "Operaciones": 4,
        "Tecnologia": 3,
    }
