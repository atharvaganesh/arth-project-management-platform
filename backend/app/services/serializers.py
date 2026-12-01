from app.models import Project, Task

def project_payload(project: Project) -> dict:
    return {
        "id": project.id, "name": project.name, "description": project.description,
        "owner_id": project.owner_id, "owner_name": project.owner.name,
        "member_count": len(project.members), "task_count": len(project.tasks),
        "members": [{"id": m.user.id, "name": m.user.name, "email": m.user.email, "joined_at": m.joined_at} for m in project.members],
        "created_at": project.created_at, "updated_at": project.updated_at,
    }

def task_payload(task: Task) -> dict:
    return {
        "id": task.id, "project_id": task.project_id, "project_owner_id": task.project.owner_id,
        "title": task.title, "description": task.description,
        "created_by_id": task.created_by_id, "assignee_id": task.assignee_id,
        "creator_name": task.creator.name, "assignee_name": task.assignee.name if task.assignee else None,
        "priority": task.priority.value, "status": task.status.value,
        "due_date": task.due_date, "created_at": task.created_at, "updated_at": task.updated_at,
    }
