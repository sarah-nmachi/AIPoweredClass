# Minimal Flask Task Service
This is a test

A tiny task API built with Flask and tested with pytest.

## Endpoints

- `GET /health` - service health check
- `GET /tasks` - list all tasks, with optional filters
- `POST /tasks` - create a task
- `PATCH /tasks/<task_id>` - update a task

### Task Fields

- `id` (integer)
- `title` (string)
- `done` (boolean)
- `due_date` (string or `null`)

`due_date` must be an ISO 8601 datetime with timezone, such as
`2026-06-01T10:00:00Z` or `2026-06-01T12:00:00+02:00`.

### Example Request Bodies

Create task:

```json
{
  "title": "Buy milk",
  "due_date": "2026-06-01T10:00:00Z"
}
```

`due_date` is optional. If omitted, it is stored as `null`.

Update task:

```json
{
  "title": "Buy milk and bread",
  "done": true,
  "due_date": "2026-06-02T08:30:00Z"
}
```

You can clear a due date with:

```json
{
  "due_date": null
}
```

### Filtering

You can filter `GET /tasks` with query parameters:

- `status=pending|completed`
- `due_before=<ISO 8601 datetime with timezone>`
- `due_after=<ISO 8601 datetime with timezone>`

Examples:

- `GET /tasks?status=pending`
- `GET /tasks?due_before=2026-06-02T00:00:00Z`
- `GET /tasks?status=completed&due_after=2026-06-01T00:00:00Z`

Filter rules:

- `status` values are `pending` (`done=false`) or `completed` (`done=true`).
- `due_before` uses strict less-than (`<`).
- `due_after` uses greater-than-or-equal (`>=`).
- Tasks with `due_date: null` are excluded from date-based filters.

### Validation Errors

Invalid `due_date`, `due_before`, or `due_after` returns HTTP 400.

Example:

```json
{
  "error": "due_date must be an ISO 8601 datetime with timezone"
}
```

## Local Setup (Windows PowerShell)

Create and activate a virtual environment:

```powershell
python -m venv .venv
(Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned) ; (& .\.venv\Scripts\Activate.ps1)
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run The Service

```powershell
python app.py
```

The API starts on `http://127.0.0.1:5000` by default.

## Run Tests

```powershell
pytest -q
```

Expected result: all tests pass.
