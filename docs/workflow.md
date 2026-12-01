# Application Workflow

```mermaid
flowchart TD
  A[Register] --> B[Login]
  B --> C[JWT access token]
  C --> D[Dashboard]
  D --> E[Create project]
  E --> F[Creator is owner and project member]
  F --> G[Owner adds registered users]
  G --> H[Project members view project]
  H --> I[Project member creates task]
  I --> J[Creator assigns task to a project member]
  J --> K[Creator or assignee updates task]
  K --> L{Complete?}
  L -->|Assignee + title + description present| M[Completed]
  L -->|Missing required detail| N[Validation / authorization error]
  N --> K
  M --> O[Dashboard statistics]
```

## User journey

1. A new user registers with name, email and password.
2. The user logs in and receives a signed, time-limited JWT.
3. The frontend stores the JWT for the current browser session and attaches it to protected API calls.
4. A user creates a project; the creator is its owner and is automatically inserted as a project member.
5. The owner adds other registered users by email.
6. Members can view the project and create tasks. Each task records its creator, optional assignee, priority, status and due date.
7. The assignee must be a member of the project.
8. Task creators and assignees can update tasks. Other users are denied.
9. A task can only be deleted while in Todo and only by the project owner.
10. A task can move to Completed only when it has an assignee and non-empty title and description.
11. Dashboard statistics count only the current user's accessible project/task data.

## Suggested demo scenario

- Register `owner@example.com` and `member@example.com`.
- Log in as the owner and create a project.
- Add the member by registered email.
- Log in as the member and open the shared project.
- Create a task and assign it to the member.
- Update the task and mark it Completed.
- Verify completed/pending dashboard totals.
- Try to edit the project as the member and try to update a task as an unrelated user; both should be rejected.
