def _register_and_login(client, email, role="job_seeker"):
    client.post("/auth/register", json={"email": email, "password": "supersecret123", "role": role})
    login = client.post("/auth/login", json={"email": email, "password": "supersecret123"})
    return login.json()["access_token"]


def test_job_seeker_cannot_create_job(client):
    token = _register_and_login(client, "seeker@example.com", role="job_seeker")
    r = client.post(
        "/jobs/",
        json={"title": "Backend Engineer", "description": "Build APIs", "company": "Acme"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 403


def test_recruiter_can_create_job(client):
    token = _register_and_login(client, "recruiter@example.com", role="recruiter")
    r = client.post(
        "/jobs/",
        json={"title": "Backend Engineer", "description": "Build APIs", "company": "Acme"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 201
    assert r.json()["title"] == "Backend Engineer"


def test_list_jobs_is_public(client):
    token = _register_and_login(client, "recruiter2@example.com", role="recruiter")
    client.post(
        "/jobs/",
        json={"title": "Data Analyst", "description": "Analyze data", "company": "Acme"},
        headers={"Authorization": f"Bearer {token}"},
    )
    r = client.get("/jobs/")
    assert r.status_code == 200
    assert len(r.json()) >= 1


def test_recruiter_cannot_delete_others_job(client):
    token_a = _register_and_login(client, "recruiterA@example.com", role="recruiter")
    job = client.post(
        "/jobs/",
        json={"title": "DevOps Engineer", "description": "Manage infra", "company": "Acme"},
        headers={"Authorization": f"Bearer {token_a}"},
    ).json()

    token_b = _register_and_login(client, "recruiterB@example.com", role="recruiter")
    r = client.delete(f"/jobs/{job['id']}", headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 403
