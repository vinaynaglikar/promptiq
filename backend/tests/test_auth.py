import pytest
from starlette.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)


def test_register_and_login_flow():
    unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "secretpassword123"
    full_name = "Alex Tester"

    # 1. Register
    reg_res = client.post("/api/auth/register", json={
        "email": unique_email,
        "password": password,
        "full_name": full_name
    })
    assert reg_res.status_code == 201
    reg_data = reg_res.json()
    assert "access_token" in reg_data
    assert reg_data["user"]["email"] == unique_email
    assert reg_data["user"]["full_name"] == full_name
    token = reg_data["access_token"]

    # 2. Duplicate registration returns 409
    dup_res = client.post("/api/auth/register", json={
        "email": unique_email,
        "password": password,
    })
    assert dup_res.status_code == 409

    # 3. Login with correct credentials
    login_res = client.post("/api/auth/login", json={
        "email": unique_email,
        "password": password
    })
    assert login_res.status_code == 200
    login_data = login_res.json()
    assert "access_token" in login_data
    assert login_data["user"]["email"] == unique_email

    # 4. Login with bad password
    bad_res = client.post("/api/auth/login", json={
        "email": unique_email,
        "password": "wrongpassword"
    })
    assert bad_res.status_code == 401

    # 5. Access /me endpoint
    me_res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == unique_email

    # 6. Access /me without token fails
    unauth_res = client.get("/api/auth/me")
    assert unauth_res.status_code == 401
