import pytest
from fastapi.testclient import TestClient
from main import app, db

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_db():
    db.clear()
    yield
    db.clear()


# ── POST /candidates ──────────────────────────────────────────────────────────

def test_create_candidate_success():
    res = client.post("/candidates", json={
        "name": "John Doe",
        "email": "john@example.com",
        "skill": "Python",
        "status": "applied",
    })
    assert res.status_code == 201
    data = res.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"
    assert data["status"] == "applied"
    assert "id" in data


def test_create_candidate_invalid_email():
    res = client.post("/candidates", json={
        "name": "Bad Email",
        "email": "not-an-email",
        "skill": "Go",
        "status": "applied",
    })
    assert res.status_code == 422


def test_create_candidate_invalid_status():
    res = client.post("/candidates", json={
        "name": "Bad Status",
        "email": "bad@example.com",
        "skill": "Java",
        "status": "hired",          # invalid
    })
    assert res.status_code == 422


def test_create_candidate_duplicate_email():
    payload = {"name": "Alice", "email": "alice@example.com", "skill": "React", "status": "applied"}
    client.post("/candidates", json=payload)
    res = client.post("/candidates", json=payload)
    assert res.status_code == 409


# ── GET /candidates ───────────────────────────────────────────────────────────

def test_get_all_candidates():
    client.post("/candidates", json={"name": "A", "email": "a@x.com", "skill": "X", "status": "applied"})
    client.post("/candidates", json={"name": "B", "email": "b@x.com", "skill": "Y", "status": "interview"})
    res = client.get("/candidates")
    assert res.status_code == 200
    assert len(res.json()) == 2


def test_get_candidates_empty():
    res = client.get("/candidates")
    assert res.status_code == 200
    assert res.json() == []


def test_get_candidates_filter_by_status():
    client.post("/candidates", json={"name": "A", "email": "a@x.com", "skill": "X", "status": "applied"})
    client.post("/candidates", json={"name": "B", "email": "b@x.com", "skill": "Y", "status": "interview"})
    client.post("/candidates", json={"name": "C", "email": "c@x.com", "skill": "Z", "status": "interview"})
    res = client.get("/candidates?status=interview")
    assert res.status_code == 200
    results = res.json()
    assert len(results) == 2
    assert all(r["status"] == "interview" for r in results)


# ── PUT /candidates/{id}/status ───────────────────────────────────────────────

def test_update_status_success():
    created = client.post("/candidates", json={
        "name": "Jane", "email": "jane@example.com", "skill": "ML", "status": "applied"
    }).json()
    res = client.put(f"/candidates/{created['id']}/status", json={"status": "interview"})
    assert res.status_code == 200
    assert res.json()["status"] == "interview"


def test_update_status_not_found():
    res = client.put("/candidates/nonexistent-id/status", json={"status": "selected"})
    assert res.status_code == 404


def test_update_status_invalid_value():
    created = client.post("/candidates", json={
        "name": "Dave", "email": "dave@example.com", "skill": "DevOps", "status": "applied"
    }).json()
    res = client.put(f"/candidates/{created['id']}/status", json={"status": "promoted"})
    assert res.status_code == 422
