from enum import Enum
from app.models.entities import Project, Task, TaskStatus

class Action(str, Enum):
    PROJECT_VIEW = "project:view"
    PROJECT_UPDATE = "project:update"
    PROJECT_DELETE = "project:delete"
    MEMBER_MANAGE = "project:manage_members"
    TASK_CREATE = "task:create"
    TASK_UPDATE = "task:update"
    TASK_DELETE = "task:delete"
    TASK_COMPLETE = "task:complete"

def authorize(user, action: Action, resource) -> bool:
    """Single PBAC decision point. No roles are used in access decisions."""
    if isinstance(resource, Project):
        is_owner = resource.owner_id == user.id
        is_member = any(member.user_id == user.id for member in resource.members)
        rules = {
            Action.PROJECT_VIEW: is_member,
            Action.PROJECT_UPDATE: is_owner,
            Action.PROJECT_DELETE: is_owner,
            Action.MEMBER_MANAGE: is_owner,
            Action.TASK_CREATE: is_member,
        }
        return rules.get(action, False)
    if isinstance(resource, Task):
        project_owner = resource.project.owner_id == user.id
        is_creator_or_assignee = resource.created_by_id == user.id or resource.assignee_id == user.id
        rules = {
            Action.TASK_UPDATE: is_creator_or_assignee,
            Action.TASK_DELETE: resource.status == TaskStatus.TODO and project_owner,
            Action.TASK_COMPLETE: bool(resource.assignee_id and resource.title.strip() and resource.description.strip()) and is_creator_or_assignee,
        }
        return rules.get(action, False)
    return False
