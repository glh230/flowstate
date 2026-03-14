"""Unit tests for user endpoints."""
import pytest


def test_health_check(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_user(client):
    resp = client.post("/api/users/register", json={
        "username": "alice",
        "email": "alice@example.com",
        "password": "securepass1",
        "timezone": "America/New_York",
        "daily_goal_minutes": 180,
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "alice"
    assert data["email"] == "alice@example.com"
    assert "hashed_password" not in data


def test_register_duplicate_username(client):
    payload = {"username": "bob", "email": "bob@example.com", "password": "pass1234"}
    client.post("/api/users/register", json=payload)
    resp = client.post("/api/users/register", json={**payload, "email": "bob2@example.com"})
    assert resp.status_code == 400
    assert "Username" in resp.json()["detail"]


def test_register_weak_password(client):
    resp = client.post("/api/users/register", json={
        "username": "charlie",
        "email": "charlie@example.com",
        "password": "short",
    })
    assert resp.status_code == 422


def test_login_success(client, registered_user):
    resp = client.post("/api/users/login", json={
        "username": "testuser",
        "password": "testpass123",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_bad_password(client, registered_user):
    resp = client.post("/api/users/login", json={
        "username": "testuser",
        "password": "wrongpassword",
    })
    assert resp.status_code == 401


def test_get_me(client, auth_headers):
    resp = client.get("/api/users/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["username"] == "testuser"


def test_update_me(client, auth_headers):
    resp = client.patch("/api/users/me", headers=auth_headers, json={"daily_goal_minutes": 300})
    assert resp.status_code == 200
    assert resp.json()["daily_goal_minutes"] == 300


def test_unauthorized_access(client):
    resp = client.get("/api/users/me")
    assert resp.status_code == 403
