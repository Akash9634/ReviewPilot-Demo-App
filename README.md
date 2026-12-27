# ReviewPilot-Demo-App

## Day 5 task management demo

The demo uses FastAPI and React with Vite. All signed-in sessions share the same in-memory task list.

### Setup on Windows PowerShell

Use Python 3.10 or later and Node.js 20.19+ or 22.12+. Run the following in PowerShell from the repository root. Copy `.env.example` only during first-time setup, then replace both placeholders with your own local values.

```powershell
Set-Location "$env:USERPROFILE\Desktop\ReviewPilot-Demo-App"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
Copy-Item .env.example .env
notepad .env
```

Start the API from the repository root and leave that terminal running.

```powershell
Set-Location "$env:USERPROFILE\Desktop\ReviewPilot-Demo-App"
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8001 --env-file .env
```

Open a second PowerShell window. Install and start the frontend from the `frontend` directory. Run `npm.cmd ci` during setup or after the lockfile changes.

```powershell
Set-Location "$env:USERPROFILE\Desktop\ReviewPilot-Demo-App\frontend"
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1
```

- Frontend [http://127.0.0.1:5173](http://127.0.0.1:5173)
- FastAPI Swagger UI [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs)
- Health check [http://127.0.0.1:8001/health](http://127.0.0.1:8001/health)

### API examples

Run these in a third PowerShell window from any directory. Use the same username and password as in your local `.env`. In Swagger, use **Authorize** with the `token` value from the login response.

```powershell
$api = 'http://127.0.0.1:8001'
Invoke-RestMethod -Uri "$api/health"
$demo = Get-Credential -Message 'Enter the demo credentials from your local .env'
$loginBody = @{
    username = $demo.UserName
    password = $demo.GetNetworkCredential().Password
} | ConvertTo-Json
$session = Invoke-RestMethod -Method Post -Uri "$api/api/auth/login" -ContentType 'application/json' -Body $loginBody
$auth = @{ Authorization = "Bearer $($session.token)" }

$task = Invoke-RestMethod -Method Post -Uri "$api/api/tasks" -Headers $auth -ContentType 'application/json' -Body '{"title":"Write smoke checklist"}'
Invoke-RestMethod -Uri "$api/api/tasks" -Headers $auth
Invoke-RestMethod -Uri "$api/api/tasks?status=open" -Headers $auth
Invoke-RestMethod -Method Patch -Uri "$api/api/tasks/$($task.id)" -Headers $auth -ContentType 'application/json' -Body '{"status":"completed"}'
Invoke-RestMethod -Uri "$api/api/tasks?status=completed" -Headers $auth
```

Expected responses on a fresh run, in request order. The login command and create command store their responses in `$session` and `$task`.

| Request | HTTP status | JSON body |
| --- | --- | --- |
| `GET /health` | 200 | `{"status":"ok"}` |
| `POST /api/auth/login` | 200 | `{"token":"<session-token>"}` |
| `POST /api/tasks` | 201 | `{"id":1,"title":"Write smoke checklist","status":"open"}` |
| `GET /api/tasks` | 200 | `[{"id":1,"title":"Write smoke checklist","status":"open"}]` |
| `GET /api/tasks?status=open` | 200 | `[{"id":1,"title":"Write smoke checklist","status":"open"}]` |
| `PATCH /api/tasks/1` | 200 | `{"id":1,"title":"Write smoke checklist","status":"completed"}` |
| `GET /api/tasks?status=completed` | 200 | `[{"id":1,"title":"Write smoke checklist","status":"completed"}]` |

Use `{"status":"open"}` to reopen a task. Omit the `status` query parameter to list all tasks. `POST /api/auth/logout` accepts the same bearer header, revokes that session, and returns `204` with an empty body.

### Manual test checklist

- [ ] Log in with an incorrect password. Confirm the UI shows **Invalid username or password.** and the API returns `401`.
- [ ] Log in with the local demo account. Confirm **Tasks** opens and the fresh list shows **No tasks yet.**
- [ ] Call `GET /api/tasks` without a token. Confirm `401` and `{"detail":"A valid session token is required."}`.
- [ ] Submit an empty or whitespace-only **Task title**. Confirm the inline error **Enter a task title.** Submit `{"title":"   "}` directly to the API and confirm `422` with a field error for `title`.
- [ ] Add two tasks. Confirm they appear under **All** and **Open**, each with status **Open**. Confirm task creation returns `201`.
- [ ] Mark one task complete. Confirm **All** shows both tasks, **Open** shows the other task, and **Completed** shows the completed task.
- [ ] Reopen the completed task. Confirm it leaves **Completed** and reappears under **Open**. Confirm a patch to an unknown numeric ID returns `404` and an unsupported status returns `422`.
- [ ] Click **Log out**. Confirm the login form returns and the old token now receives `401`.

### Reset between runs

Press `Ctrl+C` in the API terminal and rerun the API startup command from the repository root. Restarting the API clears all tasks and session tokens. Reload the frontend and log in again. The Vite process can keep running.

## Automated smoke tests

These tests exercise the running API and UI from the same checkout that Day 6 will use in GitHub Actions. Use Python 3.13 and Node.js 22 for that setup. Pytest runs both suites. HTTPX sends the API requests, while the Playwright plugin provides the browser page fixture. Use disposable demo credentials because a browser trace may contain session data.

From the demo repository root in PowerShell, install the Python test dependencies into the existing virtual environment, then install the Chromium browser:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

Pip should report successful installation, and the second command downloads the Chromium build for Playwright. Start both services as described above. Wait until the API health endpoint reports `{"status":"ok"}` and the UI shows its login page. From the demo repository root in another PowerShell terminal, run the suites independently:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_tasks_api.py --junitxml=artifacts/api-junit.xml
.\.venv\Scripts\python.exe -m pytest -q tests/test_tasks_ui.py --browser chromium --junitxml=artifacts/ui-junit.xml --output=artifacts/playwright --screenshot=only-on-failure --tracing=retain-on-failure
```

`-q` shows a short summary. Each `--junitxml` flag writes a machine-readable result even when a test fails. The browser command puts failure screenshots and trace ZIP files under `artifacts/playwright`. These paths are relative to the repository root. Expect five API tests and one UI test on a working app.

Set `DEMO_API_URL` or `DEMO_UI_URL` to override the default local addresses. The tests read `DEMO_USERNAME` and `DEMO_PASSWORD` from the test process environment or the root `.env`. Restarting the server clears the in-memory data. The tests use unique task names so existing demo tasks do not affect assertions.

For Day 6, use a clean checkout with Python 3.13 and Node.js 22, install `requirements-test.txt`, install Chromium with `python -m playwright install --with-deps chromium` on a Linux runner, and run `npm ci` in `frontend`. Set synthetic credentials in the runner environment, start the two services, and wait for readiness before running the same test modules and uploading the artifact paths above. [Playwright CI guide](https://playwright.dev/python/docs/ci)
