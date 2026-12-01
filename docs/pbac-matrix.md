# PBAC Matrix

| Action | Resource | Condition | Expected |
|---|---|---|---|
| `project:view` | Project | User has a project membership row | Allow |
| `project:view` | Project | No membership row | Deny |
| `project:update` | Project | `project.owner_id == user.id` | Allow |
| `project:delete` | Project | `project.owner_id == user.id` | Allow |
| `project:manage_members` | Project | Requester is owner | Allow |
| `task:create` | Project | Requester is a project member | Allow |
| `task:update` | Task | `created_by_id == user.id` OR `assignee_id == user.id` | Allow |
| `task:delete` | Task | `status == Todo` AND project owner is requester | Allow |
| `task:complete` | Task | Has assignee, non-empty title/description, requester creator/assignee | Allow |

A project owner is inserted into the membership association on creation to meet the view policy. Membership administration is owner-only as an explicit implementation assumption; these endpoints also have an associated PBAC action. No permission decision depends on a user role.
