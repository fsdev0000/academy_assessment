# Technical handover

Run `python3 -m backend.server` in the academy_assessment_bilal folder. Open http://127.0.0.1:8000 and enter a manager code from the terminal.

## How it works

1. **Authentication.** The sign-in form sends JSON such as `{"code":"<terminal code>"}` to `POST /api/login`. The server maps the code to a user and issues an opaque, one-hour HttpOnly, SameSite=Strict cookie. The user ID stays in the server session. Sending JSON `{}` to `POST /api/logout` revokes it.
2. **Authorisation.** On each read, backend/server.py checks the session. In backend/data.py, overview checks the manager role and joins employees to the manager using equal team IDs. The parameterised query uses only the session user ID. It selects dated, completed assessments, newest first. Other teams' rows never reach the browser.
3. **Display.** frontend/app.js renders text into a four-column table, shows loading and empty messages, and offers a retry on failure. Plain JavaScript keeps this single page easy to run. SQLite makes the relationship between a manager, employees and assessments explicit.

## Read endpoint

`GET /api/assessments` takes no parameters. Example 200 response for Engineering

```json
{
  "manager": {"name": "Sam Chen", "team": "Engineering"},
  "assessments": [
    {"employee": "Leo Park", "assessment": "Secure Coding",
     "completedOn": "2026-12-19", "status": "Completed"}
  ]
}
```

An empty team gets 200 with an empty assessments array. Errors use an error string, for example `{"error":"Manager access required"}`. Query parameters return 400, missing or expired sessions return 401, and employees receive 403.

## Limits and next steps

This is a loopback-only demo with fictional data and reusable startup codes. Each person belongs to one current team, so an employee's history follows them if they move. Confirm that rule before deployment. For production, replace the codes with company sign-in, use HTTPS with Secure cookies, a production server and persistent storage. Keep the team join and run tests/test_access.py when changing authorisation.

## Optional AI summary

After the same access check, the backend could group completions by month and assessment. Send only counts and approved topic labels to a local model. Omit names, IDs and free text, suppress small groups and keep requests separate per team. Recheck access before displaying results.

Ask for a short activity summary, such as which topics had the most completions. Completion alone cannot establish skill or proficiency. Check every topic, date and count against the query results, reject unsupported claims and show the table if validation fails. Test with known examples, including empty and unrelated teams, and have managers review samples for clarity and accuracy. No AI calls are implemented.
