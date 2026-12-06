import pytest

def test_login_success(client):
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "Admin@123"})
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "accessToken" in data
    assert "refreshToken" in data
    assert data["tokenType"] == "Bearer"

def test_login_failure(client):
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "wrong"})
    assert resp.status_code == 401

def test_get_user_info(client, admin_headers):
    resp = client.get("/api/v1/auth/info", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["username"] == "admin"
    assert "permissions" in data
    assert "menus" in data

def test_refresh_token(client, admin_token):
    # 先获取 refreshToken
    login_resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "Admin@123"})
    refresh = login_resp.json()["data"]["refreshToken"]
    resp = client.post("/api/v1/auth/refresh", json={"refreshToken": refresh})
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "accessToken" in data

def test_no_auth(client):
    resp = client.get("/api/v1/auth/info")
    assert resp.status_code == 401
