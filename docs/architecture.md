# Architecture Notes

## Component responsibilities

| Component | Responsibility |
|---|---|
| React pages/components | Login, registration, dashboard, project/task views and forms |
| Axios API service | API base URL, bearer-token injection and 401 handling |
| FastAPI routers | HTTP parsing, input/output, endpoint orchestration |
| Authentication dependency | JWT signature/expiry validation and current-user lookup |
| Services | Reusable business operations and resource serialization |
| PBAC policy engine | Centralized allow/deny decisions based on user/action/resource |
| SQLAlchemy models | Relational entities and relationships |
| Alembic | Versioned database schema migrations |
| PostgreSQL | Durable relational storage |

## Request sequence

1. React calls a protected route with `Authorization: Bearer <JWT>`.
2. `get_current_user` verifies the signature and expiry and resolves the user.
3. The router fetches the requested project/task; absent resources return 404.
4. The router invokes `require_authorization(user, Action, resource)`.
5. `authorize` evaluates a policy against ownership, membership, creator, assignee and task state.
6. A denied operation returns 403; an allowed operation is committed through SQLAlchemy.
7. The API returns a consistent success envelope.

## Deployment topology

Docker Compose creates three services: PostgreSQL (`db`), FastAPI (`backend`), and static React served by Nginx (`frontend`). The backend uses the Docker DNS service name `db` rather than `localhost` to connect to PostgreSQL. The database has a health check, and the backend runs Alembic migrations before starting Uvicorn. PostgreSQL data is stored in `postgres_data`.

## Error handling and observability

Pydantic request validation returns 422 responses. HTTP exceptions preserve intentional 401/403/404/409/422 statuses. SQLAlchemy and unexpected errors are logged internally and return non-sensitive generic 500 messages.
