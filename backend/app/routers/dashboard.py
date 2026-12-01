from fastapi import APIRouter, Depends
from sqlalchemy import func, distinct, select
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models import User, Project, ProjectMember, Task, TaskStatus
from app.schemas.common import success

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project_ids = select(ProjectMember.project_id).where(ProjectMember.user_id == user.id)
    total_projects = db.query(func.count(distinct(Project.id))).filter(Project.id.in_(project_ids)).scalar() or 0
    total_tasks = db.query(func.count(Task.id)).filter(Task.project_id.in_(project_ids)).scalar() or 0
    completed_tasks = db.query(func.count(Task.id)).filter(Task.project_id.in_(project_ids), Task.status == TaskStatus.COMPLETED).scalar() or 0
    active_projects = db.query(func.count(distinct(Task.project_id))).filter(Task.project_id.in_(project_ids), Task.status != TaskStatus.COMPLETED).scalar() or 0
    recent_projects = db.query(Project).filter(Project.id.in_(project_ids)).order_by(Project.updated_at.desc()).limit(5).all()
    recent_tasks = db.query(Task).filter(Task.project_id.in_(project_ids)).order_by(Task.updated_at.desc()).limit(6).all()
    return success({
        "total_projects": total_projects, "active_projects": active_projects,
        "total_tasks": total_tasks, "completed_tasks": completed_tasks,
        "pending_tasks": total_tasks - completed_tasks,
        "recent_projects": [{"id": p.id, "name": p.name, "description": p.description} for p in recent_projects],
        "recent_tasks": [{"id": t.id, "project_id": t.project_id, "title": t.title, "status": t.status.value, "priority": t.priority.value} for t in recent_tasks],
    })
