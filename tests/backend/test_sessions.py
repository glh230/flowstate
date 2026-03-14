"""Unit tests for focus session endpoints."""
import pytest


def test_start_session(client, auth_headers):
    resp = client.post("/api/sessions/start", headers=auth_headers, json={
        "title": "Deep work on API",
        "session_type": "deep_work",
        "planned_duration_minutes": 25,
        "energy_level": 4,
        "mood_before": 3,
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Deep work on API"
    assert data["ended_at"] is None


def test_cannot_start_two_sessions(client, auth_headers):
    client.post("/api/sessions/start", headers=auth_headers, json={"title": "Session 1"})
    resp = client.post("/api/sessions/start", headers=auth_headers, json={"title": "Session 2"})
    assert resp.status_code == 400
    assert "active session" in resp.json()["detail"]


def test_end_session(client, auth_headers):
    # End any leftover active session first
    active = client.get("/api/sessions/active", headers=auth_headers).json()
    if active and active.get("id"):
        client.post(f"/api/sessions/{active['id']}/end", headers=auth_headers, json={})
    start = client.post("/api/sessions/start", headers=auth_headers, json={"title": "To end"})
    sid = start.json()["id"]
    resp = client.post(f"/api/sessions/{sid}/end", headers=auth_headers, json={
        "mood_after": 4,
        "productivity_rating": 5,
        "focus_score": 4.2,
        "interruption_count": 1,
        "notes": "Great session!",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["ended_at"] is not None
    assert data["productivity_rating"] == 5
    assert data["ai_insight"] is not None


def test_get_active_session_none(client, auth_headers):
    resp = client.get("/api/sessions/active", headers=auth_headers)
    assert resp.status_code == 200


def test_list_sessions(client, auth_headers):
    resp = client.get("/api/sessions/", headers=auth_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_delete_session(client, auth_headers):
    # End any leftover active session first
    active = client.get("/api/sessions/active", headers=auth_headers).json()
    if active and active.get("id"):
        client.post(f"/api/sessions/{active['id']}/end", headers=auth_headers, json={})
    start = client.post("/api/sessions/start", headers=auth_headers, json={"title": "To delete"})
    sid = start.json()["id"]
    client.post(f"/api/sessions/{sid}/end", headers=auth_headers, json={})
    resp = client.delete(f"/api/sessions/{sid}", headers=auth_headers)
    assert resp.status_code == 204


def test_session_not_found(client, auth_headers):
    resp = client.get("/api/sessions/99999", headers=auth_headers)
    assert resp.status_code == 404


def test_stats_summary(client, auth_headers):
    resp = client.get("/api/stats/summary", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "today_minutes" in data
    assert "today_goal_pct" in data
