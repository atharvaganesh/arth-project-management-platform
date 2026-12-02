# ARTH Project Management Platform

A lightweight Jira/Trello-inspired project and task management application built for the ARTH Python Full Stack Developer assignment. It supports JWT authentication, project membership, task assignment and tracking, a centralized Policy-Based Access Control (PBAC) engine, dashboard statistics, REST APIs, and Docker-based development.

> **Authorization note:** This implementation uses PBAC, as required by the assignment. It does not use role-based access control (RBAC). Decisions are based on the authenticated user, requested action, and project/task attributes.

## Contents

- [Features](#features)
- [Technology stack](#technology-stack)
- [Architecture](#architecture)
- [Application workflow](#application-workflow)
- [PBAC policy matrix](#pbac-policy-matrix)
- [Database design](#database-design)
- [API overview](#api-overview)
- [Run with Docker Compose](#run-with-docker-compose-recommended)
- [Run locally without Docker](#run-locally-without-docker)
- [Tests](#tests)
- [Environment variables](#environment-variables)
- [Assumptions and trade-offs](#assumptions-and-trade-offs)
- [GitHub submission](#github-submission)

## Features

- User registration, login, logout, JWT validation, and protected API routes.
- Argon2id password hashing; plaintext passwords are never stored.
- Project creation, listing, details, update and deletion.
- Add/remove registered project members.
- Task creation, listing, update, deletion and assignment.
- Task status: `Todo`, `In Progress`, `Completed`.
- Task priority: `Low`, `Medium`, `High`.
- Search by task title/description, status and priority filters, combined filters, and pagination.
- Dashboard statistics scoped to the signed-in user's accessible projects.
- Centralized PBAC policies; API routers call the authorization service rather than duplicating access rules.
- Responsive React interface with login/register, dashboard, projects, project details, task details and My Tasks screens.
- SQLAlchemy models, Alembic migration, API tests, Swagger/OpenAPI docs, Dockerfiles and Docker Compose.

## Technology stack

| Layer | Technology |
|---|---|
| Client | React 18, Vite, React Router, Axios, responsive CSS |
| API | Python 3.12+, FastAPI, Pydantic |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy 2 |
| Migrations | Alembic |
| Authentication | JWT (PyJWT), Argon2id password hashing |
| Authorization | Centralized PBAC policy engine |
| Testing | Pytest, FastAPI TestClient, HTTPX |
| Containers | Docker, Docker Compose, Nginx for the built frontend |
| CI | GitHub Actions (backend tests and frontend build) |

## Architecture

```mermaid
flowchart TB
    U[User / Browser] --> FE[React + Vite Frontend]
    FE -->|REST + Bearer JWT| API[FastAPI Application]
    subgraph Backend
      API --> AUTH[JWT Authentication Dependency]
      API --> ROUTERS[API Routers]
      ROUTERS --> SERVICES[Business Services]
      SERVICES --> PBAC[Central PBAC Policy Engine]
      PBAC --> SERVICES
      SERVICES --> ORM[SQLAlchemy Data Layer]
    end
    ORM --> DB[(PostgreSQL)]
    API --> SWAGGER[Swagger / OpenAPI]
    TESTS[Pytest API Tests] --> API
    COMPOSE[Docker Compose] -. runs .-> FE
    COMPOSE -. runs .-> API
    COMPOSE -. runs .-> DB
```

**Request lifecycle:** the frontend sends a request with a bearer token. FastAPI validates the JWT and resolves the user. The router loads the resource and calls the centralized PBAC authorization service for protected operations. Only an allowed operation proceeds through the service/data layer to PostgreSQL. Errors use standard HTTP status codes and safe response messages.

## Application workflow

```mermaid
flowchart TD
    A[Register user] --> B[Login]
    B --> C[JWT validated on protected API calls]
    C --> D[Dashboard]
    D --> E[Create project]
    E --> F[Creator becomes project owner and member]
    F --> G[Owner adds registered members]
    G --> H[Members view project]
    H --> I[Member creates task]
    I --> J[Assign task to project member]
    J --> K[Creator or assignee updates task]
    K --> L{Completion requirements met?}
    L -->|Yes| M[Task marked Completed]
    L -->|No| N[Return validation / authorization error]
    N --> K
    M --> O[Dashboard statistics refresh]
```

## PBAC policy matrix

All protected operations use `authorize(user, action, resource)` in `backend/app/authorization/policies.py`.

| Action | Allow condition | Deny condition |
|---|---|---|
| View project | Requesting user is a project member | User is not a member |
| Update project | Requesting user is the project owner | Any other user |
| Delete project | Requesting user is the project owner | Any other user |
| Create task | Requesting user is a project member | Non-member |
| Update task | Requesting user created the task OR is its assignee | Unrelated user |
| Delete task | Task status is `Todo` AND requester is project owner | Status is not Todo OR requester is not owner |
| Complete task | Task has an assignee, non-empty title and non-empty description, and requester is creator or assignee | Any condition is not met |

`403 Forbidden` is returned when the resource exists but the policy denies the operation. `422 Unprocessable Entity` is returned when task-completion information is missing. `404 Not Found` is used for missing resources. JWT authentication errors return `401 Unauthorized`.

## Database design

Four normalized core tables are used:

- **users** — unique email, display name, password hash and timestamps.
- **projects** — project name/description, owner foreign key and timestamps.
- **project_members** — many-to-many association between users and projects; `(project_id, user_id)` is unique.
- **tasks** — project foreign key, title/description, creator, nullable assignee, priority, status, optional due date and timestamps.

```mermaid
erDiagram
  USERS ||--o{ PROJECTS : owns
  USERS ||--o{ PROJECT_MEMBERS : joins
  PROJECTS ||--o{ PROJECT_MEMBERS : contains
  PROJECTS ||--o{ TASKS : contains
  USERS ||--o{ TASKS : creates
  USERS o|--o{ TASKS : assigned
  USERS {
    int id PK
    string name
    string email UK
    string password_hash
    datetime created_at
  }
  PROJECTS {
    int id PK
    string name
    text description
    int owner_id FK
  }
  PROJECT_MEMBERS {
    int id PK
    int project_id FK
    int user_id FK
    datetime joined_at
  }
  TASKS {
    int id PK
    int project_id FK
    string title
    text description
    int created_by_id FK
    int assignee_id FK
    enum priority
    enum status
    datetime due_date
  }
```

The owner is automatically inserted into `project_members`, so owner project visibility is consistent with the member-only visibility rule. A project deletion cascades to memberships and tasks. Removing a member clears task assignments to that member in that project before deleting the membership.

## API overview

Interactive API docs are generated by FastAPI:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health check: `http://localhost:8000/health`

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/api/auth/register` | Register | No |
| POST | `/api/auth/login` | Login and get JWT | No |
| POST | `/api/auth/logout` | Logout acknowledgement (client discards token) | Yes |
| GET | `/api/auth/me` | Current user | Yes |
| POST | `/api/projects` | Create project | Yes |
| GET | `/api/projects` | List accessible projects | Yes |
| GET | `/api/projects/{project_id}` | Project details | Yes + PBAC |
| PUT | `/api/projects/{project_id}` | Update project | Owner |
| DELETE | `/api/projects/{project_id}` | Delete project | Owner |
| GET | `/api/projects/{project_id}/members` | List members | Project member |
| POST | `/api/projects/{project_id}/members` | Add member by email | Owner |
| DELETE | `/api/projects/{project_id}/members/{user_id}` | Remove member | Owner |
| POST | `/api/projects/{project_id}/tasks` | Create task | Project member |
| GET | `/api/projects/{project_id}/tasks` | Project tasks; search/filter/page | Project member |
| GET | `/api/tasks` | Search/filter/page across accessible projects | Yes |
| GET | `/api/tasks/{task_id}` | Task details | Project member |
| PUT/PATCH | `/api/tasks/{task_id}` | Update task | Creator or assignee |
| DELETE | `/api/tasks/{task_id}` | Delete eligible Todo task | Project owner + Todo |
| GET | `/api/dashboard/stats` | User-scoped dashboard stats | Yes |

Task listing query parameters: `search`, `status`, `priority`, `project_id` (global list), `mine` (global list: tasks created by or assigned to current user), `page` and `limit`. Example:

```http
GET /api/tasks?search=release&status=Todo&priority=High&page=1&limit=10
Authorization: Bearer <access_token>
```

Successful responses have `{ "success": true, "message": "...", "data": ... }`. Error responses include a safe message and, for validation failures, field details. FastAPI's generated OpenAPI schema includes request/response models and bearer authentication.

## Run with Docker Compose (recommended)

Prerequisites: Docker Desktop (Windows/Mac) or Docker Engine + Docker Compose plugin (Linux).

1. Extract/clone this repository and open a terminal in the repository root.
2. Copy the environment sample:

   **Windows PowerShell**
   ```powershell
   Copy-Item .env.example .env
   ```

   **macOS/Linux**
   ```bash
   cp .env.example .env
   ```

3. Edit `.env`. Change `POSTGRES_PASSWORD` and replace `SECRET_KEY` with a long random value.
4. Start everything:

   ```bash
   docker compose up --build
   ```

5. Open:
   - Frontend: `http://localhost:8080`
   - API: `http://localhost:8000`
   - Swagger: `http://localhost:8000/docs`

The backend waits for the database health check and runs `alembic upgrade head` before serving. PostgreSQL data is persisted in the `postgres_data` named volume. Stop containers with `Ctrl+C`; remove containers with `docker compose down`. To also erase database data, use `docker compose down -v` (destructive).

## Run locally without Docker

Prerequisites: Python 3.12+, Node.js 22+, and a running PostgreSQL instance.

### Backend (PowerShell example)

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit DATABASE_URL and SECRET_KEY in backend/.env
$env:PYTHONPATH = "."
alembic upgrade head
uvicorn app.main:app --reload
```

On macOS/Linux, activate with `source .venv/bin/activate` and export `PYTHONPATH=.`.

### Frontend (second terminal)

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Vite normally serves at `http://localhost:5173`. Set `VITE_API_URL=http://localhost:8000` in `frontend/.env` when using the local backend.

## Tests

Run backend API tests from `backend/`:

```bash
pip install -r requirements.txt
PYTHONPATH=. pytest -q
```

The test suite uses an isolated in-memory SQLite database and exercises registration/login, project creation, owner membership, project visibility and ownership restrictions, member task creation, creator/assignee task updates, task deletion constraints, completion validation, and dashboard statistics. The Docker runtime uses PostgreSQL.

## Environment variables

| Variable | Purpose | Example / default |
|---|---|---|
| `POSTGRES_DB` | Docker database name | `arth_pm` |
| `POSTGRES_USER` | Docker database user | `arth_user` |
| `POSTGRES_PASSWORD` | Docker database password | Set a private value |
| `SECRET_KEY` | JWT signing secret | Generate a random 32+ character value |
| `DATABASE_URL` | Backend SQLAlchemy URL | `postgresql+psycopg://...` |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime | `60` |
| `ENVIRONMENT` | Runtime environment | `development` |
| `CORS_ALLOWED_ORIGINS` | Allowed browser origins | local frontend URLs |
| `VITE_API_URL` | Frontend API base URL | `http://localhost:8000` |

Never commit `.env` files or real credentials. Only `.env.example` is intended for source control.

## Assumptions and trade-offs

1. **Owner membership:** project creators are also automatically added as members because project visibility is member-only.
2. **Membership administration:** only the project owner can add or remove members. A project owner cannot remove themselves.
3. **Assignment eligibility:** a task assignee must already be a member of that project.
4. **Member removal:** assignments in that project belonging to the removed member are cleared (`assignee_id = NULL`) before removing membership.
5. **Project deletion:** memberships and tasks are deleted with the project through database cascade behavior.
6. **Completion information:** a task must have a non-empty title, non-empty description, and an assignee to enter `Completed`. The backend is authoritative for this validation.
7. **Dashboard definitions:** `active_projects` counts accessible projects having at least one task that is not Completed. `pending_tasks` counts accessible tasks whose status is not Completed.
8. **Logout:** access JWTs are stateless and are not revoked server-side in this baseline. The frontend discards its session-scoped token on logout; tokens expire after the configured lifetime. A refresh/revocation-token mechanism is a possible extension.
9. **Frontend token storage:** the baseline stores the access token in `sessionStorage`, which is cleared when the browser session ends. HttpOnly Secure cookies and CSRF protection would be preferable for a hardened production deployment.
10. **Task update rule:** only the creator or assignee can update a task. A project owner has no implicit task-update bypass; the owner can delete only Todo tasks per the stated policy.
11. **Bonus scope:** refresh tokens, email notifications, activity history, Redis, background workers and WebSockets are not included because mandatory PBAC, core CRUD, integration and containerization take priority.

## GitHub submission

This project folder is already initialized as a Git repository with four meaningful milestone commits and a GitHub Actions workflow. The ZIP includes the `.git` history. To publish it under your GitHub account:

1. Create a new empty repository on GitHub named `arth-project-management-platform` (do not initialize it with a README or license).
2. In this extracted project folder run:

   ```bash
   git remote add origin https://github.com/<your-username>/arth-project-management-platform.git
   git branch -M main
   git push -u origin main
   ```

3. Replace `<your-username>` with your GitHub username. Do not push `.env` or private credentials. You can set your Git author identity before your next commit with `git config user.name` and `git config user.email`.

The ZIP archive preserves local Git history, but it does not create a GitHub remote or publish code by itself. If you choose GitHub's browser-based file upload instead of `git push`, the uploaded files will not carry the local commit history.
# arth-project-management-platform
