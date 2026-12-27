import os
from secrets import compare_digest, token_urlsafe
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, StringConstraints


TaskStatus = Literal["open", "completed"]


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str


class CreateTask(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class UpdateTask(BaseModel):
    status: TaskStatus


class Task(BaseModel):
    id: int
    title: str
    status: TaskStatus


app = FastAPI(title="ReviewPilot Task Demo")
bearer = HTTPBearer(auto_error=False)
sessions: set[str] = set()
tasks: dict[int, Task] = {}


def unauthorized(detail: str) -> HTTPException:
    return HTTPException(401, detail, headers={"WWW-Authenticate": "Bearer"})


async def require_session(
    auth: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> str:
    if auth is None or auth.credentials not in sessions:
        raise unauthorized("A valid session token is required.")
    return auth.credentials


Session = Annotated[str, Depends(require_session)]


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/auth/login")
async def login(credentials: LoginRequest) -> LoginResponse:
    username = os.getenv("DEMO_USERNAME")
    password = os.getenv("DEMO_PASSWORD")
    if not username or not password:
        raise HTTPException(503, "Demo credentials are not configured.")
    username_matches = compare_digest(credentials.username.encode(), username.encode())
    password_matches = compare_digest(credentials.password.encode(), password.encode())
    if not (username_matches and password_matches):
        raise unauthorized("Invalid username or password.")

    token = token_urlsafe(32)
    sessions.add(token)
    return LoginResponse(token=token)


@app.post("/api/auth/logout", status_code=204)
async def logout(token: Session) -> Response:
    sessions.discard(token)
    return Response(status_code=204)


@app.get("/api/tasks", dependencies=[Depends(require_session)])
async def list_tasks(status: TaskStatus | None = None) -> list[Task]:
    return [task for task in tasks.values() if status is None or task.status == status]


@app.post("/api/tasks", status_code=201, dependencies=[Depends(require_session)])
async def create_task(request: CreateTask) -> Task:
    task = Task(id=len(tasks) + 1, title=request.title, status="open")
    tasks[task.id] = task
    return task


@app.patch("/api/tasks/{id}", dependencies=[Depends(require_session)])
async def update_task(id: int, request: UpdateTask) -> Task:
    task = tasks.get(id)
    if task is None:
        raise HTTPException(404, "Task not found.")
    task.status = request.status
    return task
