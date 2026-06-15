from tests.conftest import client


def test_health_and_ready():
    c = client()
    assert c.get("/healthz").status_code == 200
    assert c.get("/readyz").json()["status"] == "ready"
    assert c.get("/metrics").json()["users"] >= 2
