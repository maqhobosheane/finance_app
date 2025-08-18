from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root():
    r = client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert data.get("ok") is True
    assert data.get("service") == "s-stash"

def test_tips_requires_user_header():
    r = client.get("/tips/today")
    assert r.status_code == 401
