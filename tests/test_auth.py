def test_register_creates_unverified_user(client):
    r = client.post("/auth/register", json={
        "email": "seeker@example.com",
        "password": "supersecret123",
        "full_name": "Jane Seeker",
        "role": "job_seeker",
    })
    assert r.status_code == 201
    data = r.json()
    assert data["email"] == "seeker@example.com"
    assert data["is_verified"] is False


def test_register_duplicate_email_rejected(client):
    payload = {"email": "dupe@example.com", "password": "pass12345"}
    client.post("/auth/register", json=payload)
    r = client.post("/auth/register", json=payload)
    assert r.status_code == 400


def test_login_wrong_password_rejected(client):
    client.post("/auth/register", json={"email": "user@example.com", "password": "correcthorse"})
    r = client.post("/auth/login", json={"email": "user@example.com", "password": "wrongpass"})
    assert r.status_code == 401


def test_login_success_returns_token(client):
    client.post("/auth/register", json={"email": "user2@example.com", "password": "correcthorse"})
    r = client.post("/auth/login", json={"email": "user2@example.com", "password": "correcthorse"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_protected_route_requires_token(client):
    r = client.get("/users/me")
    assert r.status_code == 401


def test_protected_route_with_valid_token(client):
    client.post("/auth/register", json={"email": "user3@example.com", "password": "correcthorse"})
    login = client.post("/auth/login", json={"email": "user3@example.com", "password": "correcthorse"})
    token = login.json()["access_token"]

    r = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "user3@example.com"
