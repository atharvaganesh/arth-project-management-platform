from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models import User, Project, ProjectMember, Task, TaskStatus, TaskPriority
from app.schemas.tasks import TaskCreate, TaskUpdate
from app.schemas.common import success
from app.authorization.policies import Action
from app.services.access import require_authorization
from app.services.serializers import task_payload

router = APIRouter(tags=["Tasks"])

def load_task(db: Session, task_id: int) -> Task:
    task = db.query(Task).options(joinedload(Task.project).joinedload(Project.members), joinedload(Task.project).joinedload(Project.owner), joinedload(Task.creator), joinedload(Task.assignee)).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

def validate_assignee(db: Session, project_id: int, assignee_id: int | None):
    if assignee_id is None:
        return
    member = db.query(ProjectMember).filter_by(project_id=project_id, user_id=assignee_id).first()
    if member is None:
        raise HTTPException(status_code=422, detail="Assignee must be a member of this project")

def paginated_tasks(query, page: int, limit: int):
    total = query.count()
    rows = query.order_by(Task.updated_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"items": [task_payload(t) for t in rows], "page": page, "limit": limit, "total": total, "total_pages": (total + limit - 1) // limit}

@router.post("/api/projects/{project_id}/tasks", status_code=status.HTTP_201_CREATED)
def create_task(project_id: int, payload: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.query(Project).options(joinedload(Project.members)).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    require_authorization(user, Action.TASK_CREATE, project)
    validate_assignee(db, project.id, payload.assignee_id)
    task = Task(project_id=project.id, title=payload.title.strip(), description=payload.description.strip(), created_by_id=user.id, assignee_id=payload.assignee_id, priority=payload.priority, status=TaskStatus.TODO, due_date=payload.due_date)
    db.add(task); db.commit()
    return success(task_payload(load_task(db, task.id)), "Task created")

@router.get("/api/projects/{project_id}/tasks")
def list_project_tasks(project_id: int, search: str | None = None, status_filter: TaskStatus | None = Query(default=None, alias="status"), priority: TaskPriority | None = None, page: int = Query(default=1, ge=1), limit: int = Query(default=10, ge=1, le=100), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.query(Project).options(joinedload(Project.members)).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    require_authorization(user, Action.PROJECT_VIEW, project)
    query = db.query(Task).options(joinedload(Task.project).joinedload(Project.owner), joinedload(Task.creator), joinedload(Task.assignee)).filter(Task.project_id == project_id)
    if search:
        term = f"%{search.strip()}%"; query = query.filter(or_(Task.title.ilike(term), Task.description.ilike(term)))
    if status_filter: query = query.filter(Task.status == status_filter)
    if priority: query = query.filter(Task.priority == priority)
    return success(paginated_tasks(query, page, limit))

@router.get("/api/tasks")
def search_tasks(search: str | None = None, status_filter: TaskStatus | None = Query(default=None, alias="status"), priority: TaskPriority | None = None, project_id: int | None = None, mine: bool = False, page: int = Query(default=1, ge=1), limit: int = Query(default=10, ge=1, le=100), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    accessible_ids = select(ProjectMember.project_id).where(ProjectMember.user_id == user.id)
    query = db.query(Task).options(joinedload(Task.project).joinedload(Project.owner), joinedload(Task.creator), joinedload(Task.assignee)).filter(Task.project_id.in_(accessible_ids))
    if mine: query = query.filter(or_(Task.created_by_id == user.id, Task.assignee_id == user.id))
    if project_id: query = query.filter(Task.project_id == project_id)
    if search:
        term = f"%{search.strip()}%"; query = query.filter(or_(Task.title.ilike(term), Task.description.ilike(term)))
    if status_filter: query = query.filter(Task.status == status_filter)
    if priority: query = query.filter(Task.priority == priority)
    return success(paginated_tasks(query, page, limit))

@router.get("/api/tasks/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = load_task(db, task_id)
    require_authorization(user, Action.PROJECT_VIEW, task.project)
    return success(task_payload(task))

@router.put("/api/tasks/{task_id}")
@router.patch("/api/tasks/{task_id}")
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = load_task(db, task_id)
    require_authorization(user, Action.TASK_UPDATE, task)
    changes = payload.model_dump(exclude_unset=True)
    if "assignee_id" in changes:
        validate_assignee(db, task.project_id, changes["assignee_id"])
    requested_status = changes.get("status")
    for key, value in changes.items():
        if key in {"title", "description"} and value is not None:
            value = value.strip()
        if value is not None or key == "assignee_id":
            setattr(task, key, value)
    if requested_status == TaskStatus.COMPLETED:
        if not task.assignee_id:
            raise HTTPException(status_code=422, detail="Assign this task to a project member before completing it")
        if not task.title.strip() or not task.description.strip():
            raise HTTPException(status_code=422, detail="Complete the task title and description before marking it Completed")
        require_authorization(user, Action.TASK_COMPLETE, task)
    elif task.status == TaskStatus.COMPLETED:
        # An already completed task must still satisfy its completion policy before edits.
        require_authorization(user, Action.TASK_COMPLETE, task)
    db.commit()
    return success(task_payload(load_task(db, task.id)), "Task updated")

@router.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = load_task(db, task_id)
    require_authorization(user, Action.TASK_DELETE, task)
    db.delete(task); db.commit()
    return success({"deleted": True}, "Task deleted")
