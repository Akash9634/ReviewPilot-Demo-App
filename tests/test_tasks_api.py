from uuid import uuid4


def test_health(api_client):
    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_tasks_require_authentication(api_client):
    response = api_client.get("/api/tasks")

    assert response.status_code == 401


def test_login_rejects_invalid_password(api_client, demo_credentials):
    credentials = {**demo_credentials, "password": demo_credentials["password"] + "-invalid"}
    response = api_client.post("/api/auth/login", json=credentials)

    assert response.status_code == 401


def test_rejects_blank_title(api_client, auth_headers):
    response = api_client.post("/api/tasks", json={"title": "   "}, headers=auth_headers)

    assert response.status_code == 422


def test_create_complete_and_filter_task(api_client, auth_headers):
    title = f"API task {uuid4().hex}"
    created = api_client.post("/api/tasks", json={"title": title}, headers=auth_headers)

    assert created.status_code == 201
    task = created.json()
    assert task["title"] == title
    assert task["status"] == "open"
    task_id = task["id"]

    listed = api_client.get("/api/tasks", params={"status": "open"}, headers=auth_headers)
    assert listed.status_code == 200
    assert task in listed.json()

    updated = api_client.patch(
        f"/api/tasks/{task_id}", json={"status": "completed"}, headers=auth_headers,
    )
    assert updated.status_code == 200
    assert updated.json() == {**task, "status": "completed"}

    completed = api_client.get("/api/tasks", params={"status": "completed"}, headers=auth_headers)
    assert completed.status_code == 200
    assert updated.json() in completed.json()

    still_open = api_client.get("/api/tasks", params={"status": "open"}, headers=auth_headers)
    assert still_open.status_code == 200
    assert all(item["id"] != task_id for item in still_open.json())
