# House Rules

1. **Validate input on every endpoint.** No endpoint accepts a request without validating its input.

2. **Use the standard JSON error shape with these status codes:**
   - `409 Conflict` — when the email already exists.
   - `400 Bad Request` — when the input is invalid.
   - `404 Not Found` — when the user is not found.

3. **Every endpoint ships with a pytest test** that covers the happy path and at least one error path.
