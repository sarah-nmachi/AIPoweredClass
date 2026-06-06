from app import create_app


def test_health_endpoint() -> None:
    app = create_app()
    client = app.test_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_create_and_list_task() -> None:
    app = create_app()
    client = app.test_client()

    created = client.post("/tasks", json={"title": "Buy milk"})
    listed = client.get("/tasks")

    assert created.status_code == 201
    assert created.get_json() == {
        "id": 1,
        "title": "Buy milk",
        "done": False,
        "due_date": None,
    }
    assert listed.status_code == 200
    assert listed.get_json() == {
        "tasks": [{"id": 1, "title": "Buy milk", "done": False, "due_date": None}]
    }


def test_create_task_requires_title() -> None:
    app = create_app()
    client = app.test_client()

    response = client.post("/tasks", json={})

    assert response.status_code == 400
    assert response.get_json() == {"error": "title is required"}


def test_update_task() -> None:
    app = create_app()
    client = app.test_client()

    client.post("/tasks", json={"title": "Do homework"})
    updated = client.patch("/tasks/1", json={"done": True, "title": "Do math homework"})

    assert updated.status_code == 200
    assert updated.get_json() == {
        "id": 1,
        "title": "Do math homework",
        "done": True,
        "due_date": None,
    }


def test_create_task_with_valid_due_date() -> None:
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/tasks",
        json={"title": "Submit report", "due_date": "2026-06-01T10:00:00Z"},
    )

    assert response.status_code == 201
    assert response.get_json() == {
        "id": 1,
        "title": "Submit report",
        "done": False,
        "due_date": "2026-06-01T10:00:00Z",
    }


def test_create_task_rejects_invalid_due_date() -> None:
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/tasks", json={"title": "Bad date", "due_date": "2026/06/01"}
    )

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "due_date must be an ISO 8601 datetime with timezone"
    }


def test_create_task_rejects_timezone_naive_due_date() -> None:
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/tasks", json={"title": "Naive", "due_date": "2026-06-01T10:00:00"}
    )

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "due_date must be an ISO 8601 datetime with timezone"
    }


def test_patch_task_updates_due_date() -> None:
    app = create_app()
    client = app.test_client()

    client.post("/tasks", json={"title": "Do homework"})
    response = client.patch("/tasks/1", json={"due_date": "2026-06-03T12:30:00Z"})

    assert response.status_code == 200
    assert response.get_json()["due_date"] == "2026-06-03T12:30:00Z"


def test_patch_task_allows_clearing_due_date() -> None:
    app = create_app()
    client = app.test_client()

    client.post(
        "/tasks", json={"title": "Clear date", "due_date": "2026-06-03T12:30:00Z"}
    )
    response = client.patch("/tasks/1", json={"due_date": None})

    assert response.status_code == 200
    assert response.get_json()["due_date"] is None


def test_patch_task_rejects_invalid_due_date_without_mutation() -> None:
    app = create_app()
    client = app.test_client()

    client.post(
        "/tasks", json={"title": "Stable", "due_date": "2026-06-01T10:00:00Z"}
    )
    response = client.patch(
        "/tasks/1",
        json={"title": "Updated title", "due_date": "not-a-date"},
    )

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "due_date must be an ISO 8601 datetime with timezone"
    }

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert listed.get_json()["tasks"] == [
        {
            "id": 1,
            "title": "Stable",
            "done": False,
            "due_date": "2026-06-01T10:00:00Z",
        }
    ]


def test_filter_status_pending() -> None:
    app = create_app()
    client = app.test_client()

    client.post("/tasks", json={"title": "One"})
    client.post("/tasks", json={"title": "Two"})
    client.patch("/tasks/2", json={"done": True})

    response = client.get("/tasks?status=pending")

    assert response.status_code == 200
    assert response.get_json()["tasks"] == [
        {"id": 1, "title": "One", "done": False, "due_date": None}
    ]


def test_filter_status_completed() -> None:
    app = create_app()
    client = app.test_client()

    client.post("/tasks", json={"title": "One"})
    client.post("/tasks", json={"title": "Two"})
    client.patch("/tasks/2", json={"done": True})

    response = client.get("/tasks?status=completed")

    assert response.status_code == 200
    assert response.get_json()["tasks"] == [
        {"id": 2, "title": "Two", "done": True, "due_date": None}
    ]


def test_filter_due_before_excludes_null_due_dates() -> None:
    app = create_app()
    client = app.test_client()

    client.post(
        "/tasks", json={"title": "Early", "due_date": "2026-06-01T09:00:00Z"}
    )
    client.post(
        "/tasks", json={"title": "Late", "due_date": "2026-06-03T09:00:00Z"}
    )
    client.post("/tasks", json={"title": "No date"})

    response = client.get("/tasks?due_before=2026-06-02T00:00:00Z")

    assert response.status_code == 200
    assert response.get_json()["tasks"] == [
        {"id": 1, "title": "Early", "done": False, "due_date": "2026-06-01T09:00:00Z"}
    ]


def test_filter_due_after_includes_boundary_value() -> None:
    app = create_app()
    client = app.test_client()

    client.post(
        "/tasks", json={"title": "Boundary", "due_date": "2026-06-02T00:00:00Z"}
    )
    client.post(
        "/tasks", json={"title": "Before", "due_date": "2026-06-01T23:59:59Z"}
    )

    response = client.get("/tasks?due_after=2026-06-02T00:00:00Z")

    assert response.status_code == 200
    assert response.get_json()["tasks"] == [
        {
            "id": 1,
            "title": "Boundary",
            "done": False,
            "due_date": "2026-06-02T00:00:00Z",
        }
    ]


def test_filter_combination_status_and_due_before() -> None:
    app = create_app()
    client = app.test_client()

    client.post(
        "/tasks", json={"title": "Pending early", "due_date": "2026-06-01T09:00:00Z"}
    )
    client.post(
        "/tasks", json={"title": "Pending late", "due_date": "2026-06-03T09:00:00Z"}
    )
    client.post(
        "/tasks", json={"title": "Completed early", "due_date": "2026-06-01T08:00:00Z"}
    )
    client.patch("/tasks/3", json={"done": True})

    response = client.get(
        "/tasks?status=pending&due_before=2026-06-02T00:00:00Z"
    )

    assert response.status_code == 200
    assert response.get_json()["tasks"] == [
        {
            "id": 1,
            "title": "Pending early",
            "done": False,
            "due_date": "2026-06-01T09:00:00Z",
        }
    ]


def test_filter_rejects_invalid_status() -> None:
    app = create_app()
    client = app.test_client()

    response = client.get("/tasks?status=in-progress")

    assert response.status_code == 400
    assert response.get_json() == {"error": "status must be 'pending' or 'completed'"}


def test_filter_rejects_invalid_due_before() -> None:
    app = create_app()
    client = app.test_client()

    response = client.get("/tasks?due_before=tomorrow")

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "due_before must be an ISO 8601 datetime with timezone"
    }


def test_filter_rejects_invalid_due_after() -> None:
    app = create_app()
    client = app.test_client()

    response = client.get("/tasks?due_after=tomorrow")

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "due_after must be an ISO 8601 datetime with timezone"
    }


def test_update_nonexistent_task_still_404() -> None:
    app = create_app()
    client = app.test_client()

    response = client.patch("/tasks/999", json={"due_date": "2026-06-01T00:00:00Z"})

    assert response.status_code == 404
