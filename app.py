from datetime import datetime, timezone

from flask import Flask, abort, render_template, request


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["TESTING"] = False

    tasks: list[dict] = []
    next_id = 1

    def parse_iso_datetime(value: str, field_name: str) -> datetime | None:
        if not isinstance(value, str):
            return None

        raw = value.strip()
        if not raw:
            return None

        normalized = raw.replace("Z", "+00:00")

        try:
            parsed = datetime.fromisoformat(normalized)
        except ValueError:
            return None

        if parsed.tzinfo is None:
            return None

        return parsed

    def normalize_due_date(value: object) -> tuple[str | None, str | None]:
        if value is None:
            return None, None

        parsed = parse_iso_datetime(value, "due_date")
        if parsed is None:
            return None, "due_date must be an ISO 8601 datetime with timezone"

        normalized = parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        return normalized, None

    def normalize_task(task: dict) -> dict:
        if "due_date" not in task:
            task["due_date"] = None
        return task

    @app.get("/health")
    def health() -> tuple[dict, int]:
        return {"status": "ok"}, 200

    @app.get("/")
    def index() -> str:
        return render_template("index.html")

    @app.get("/tasks")
    def list_tasks() -> tuple[dict, int]:
        normalized_tasks = [normalize_task(task.copy()) for task in tasks]

        status = request.args.get("status")
        due_before_raw = request.args.get("due_before")
        due_after_raw = request.args.get("due_after")

        if status is not None:
            status_value = status.strip().lower()
            if status_value not in {"pending", "completed"}:
                return {"error": "status must be 'pending' or 'completed'"}, 400
            expected_done = status_value == "completed"
            normalized_tasks = [
                task for task in normalized_tasks if bool(task.get("done")) is expected_done
            ]

        due_before = None
        if due_before_raw is not None:
            due_before = parse_iso_datetime(due_before_raw, "due_before")
            if due_before is None:
                return {
                    "error": "due_before must be an ISO 8601 datetime with timezone"
                }, 400

        due_after = None
        if due_after_raw is not None:
            due_after = parse_iso_datetime(due_after_raw, "due_after")
            if due_after is None:
                return {
                    "error": "due_after must be an ISO 8601 datetime with timezone"
                }, 400

        if due_before is not None:
            filtered: list[dict] = []
            for task in normalized_tasks:
                task_due = task.get("due_date")
                if task_due is None:
                    continue
                parsed_due = parse_iso_datetime(task_due, "due_date")
                if parsed_due is None:
                    continue
                if parsed_due < due_before:
                    filtered.append(task)
            normalized_tasks = filtered

        if due_after is not None:
            filtered = []
            for task in normalized_tasks:
                task_due = task.get("due_date")
                if task_due is None:
                    continue
                parsed_due = parse_iso_datetime(task_due, "due_date")
                if parsed_due is None:
                    continue
                if parsed_due >= due_after:
                    filtered.append(task)
            normalized_tasks = filtered

        return {"tasks": normalized_tasks}, 200

    @app.post("/tasks")
    def create_task() -> tuple[dict, int]:
        nonlocal next_id

        payload = request.get_json(silent=True) or {}
        title = str(payload.get("title", "")).strip()

        if not title:
            return {"error": "title is required"}, 400

        due_date = None
        if "due_date" in payload:
            due_date, error = normalize_due_date(payload.get("due_date"))
            if error is not None:
                return {"error": error}, 400

        task = {"id": next_id, "title": title, "done": False, "due_date": due_date}
        tasks.append(task)
        next_id += 1
        return task, 201

    @app.patch("/tasks/<int:task_id>")
    def update_task(task_id: int) -> tuple[dict, int]:
        payload = request.get_json(silent=True) or {}
        task = next((item for item in tasks if item["id"] == task_id), None)

        if task is None:
            abort(404)

        normalized_task = normalize_task(task)

        new_title = None
        if "title" in payload:
            new_title = str(payload["title"]).strip()
            if not new_title:
                return {"error": "title must not be empty"}, 400

        new_due_date = None
        has_due_date_update = "due_date" in payload
        if has_due_date_update:
            new_due_date, error = normalize_due_date(payload.get("due_date"))
            if error is not None:
                return {"error": error}, 400

        if new_title is not None:
            normalized_task["title"] = new_title

        if "done" in payload:
            normalized_task["done"] = bool(payload["done"])

        if has_due_date_update:
            normalized_task["due_date"] = new_due_date

        return normalized_task, 200

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
