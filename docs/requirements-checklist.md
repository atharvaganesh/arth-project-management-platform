# Assignment Requirements Checklist

| Requirement | Implementation | Status |
|---|---|---|
| User registration/login/logout | FastAPI auth routes, JWT, Argon2id | Implemented |
| Protected APIs | Shared JWT dependency | Implemented |
| Create/view/update/delete projects | Project router and PBAC | Implemented |
| Add/remove members | Owner-only membership routes | Implemented |
| Create/view/update/delete tasks | Task router and PBAC | Implemented |
| Task search | Title and description search | Implemented |
| Task status/priority filters | Query parameters | Implemented |
| Pagination | `page`, `limit`, total metadata | Implemented |
| All seven mandatory PBAC policies | Central policy engine | Implemented |
| Relational database schema | Users, projects, project_members, tasks | Implemented |
| React login/register/dashboard/projects/task screens | React/Vite pages | Implemented |
| Dashboard stats | User-scoped API | Implemented |
| Responsive UI and feedback | CSS breakpoints, loading/empty/error states | Implemented |
| REST API and Swagger | FastAPI OpenAPI | Implemented |
| Centralized error handling/logging | FastAPI exception handlers | Implemented |
| Database migrations | Alembic initial revision | Included |
| Unit/API tests | Pytest API workflow and policy tests | Included |
| Dockerfiles and Compose | Backend, frontend, PostgreSQL | Included; runtime not executed here |
| README and .env.example | Root documentation and sample config | Included |
| GitHub Actions | Backend test + frontend build workflow | Included |
| Git history | Initialize/commit after downloading | User action required |
| GitHub remote publication | Must be created under user's account | User action required |
