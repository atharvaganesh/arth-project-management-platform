from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models import User, Project, ProjectMember, Task
from app.schemas.projects import ProjectCreate, ProjectUpdate, MemberCreate
from app.schemas.common import success
from app.authorization.policies import Action
from app.services.access import require_authorization
from app.services.serializers import project_payload

router = APIRouter(prefix="/api/projects", tags=["Projects and Members"])

def load_project(db: Session, project_id: int) -> Project:
    project = db.query(Project).options(joinedload(Project.owner), joinedload(Project.members).joinedload(ProjectMember.user), joinedload(Project.tasks)).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.post("", status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = Project(name=payload.name.strip(), description=payload.description.strip(), owner_id=user.id)
    db.add(project); db.flush()
    # Project owner is also made a member to satisfy the project-visibility policy.
    db.add(ProjectMember(project_id=project.id, user_id=user.id))
    db.commit()
    return success(project_payload(load_project(db, project.id)), "Project created")

@router.get("")
def list_projects(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    projects = db.query(Project).join(ProjectMember).filter(ProjectMember.user_id == user.id).options(joinedload(Project.owner), joinedload(Project.members).joinedload(ProjectMember.user), joinedload(Project.tasks)).order_by(Project.updated_at.desc()).all()
    return success([project_payload(p) for p in projects])

@router.get("/{project_id}")
def get_project(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = load_project(db, project_id)
    require_authorization(user, Action.PROJECT_VIEW, project)
    return success(project_payload(project))

@router.put("/{project_id}")
def update_project(project_id: int, payload: ProjectUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = load_project(db, project_id)
    require_authorization(user, Action.PROJECT_UPDATE, project)
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(project, key, value.strip())
    db.commit()
    return success(project_payload(load_project(db, project.id)), "Project updated")

@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = load_project(db, project_id)
    require_authorization(user, Action.PROJECT_DELETE, project)
    db.delete(project); db.commit()
    return success({"deleted": True}, "Project deleted")

@router.get("/{project_id}/members")
def list_members(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = load_project(db, project_id)
    require_authorization(user, Action.PROJECT_VIEW, project)
    return success(project_payload(project)["members"])

@router.post("/{project_id}/members", status_code=status.HTTP_201_CREATED)
def add_member(project_id: int, payload: MemberCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = load_project(db, project_id)
    require_authorization(user, Action.MEMBER_MANAGE, project)
    target = db.query(User).filter(User.email == payload.email.lower()).first()
    if target is None:
        raise HTTPException(status_code=404, detail="Registered user not found")
    if any(m.user_id == target.id for m in project.members):
        raise HTTPException(status_code=409, detail="User is already a project member")
    db.add(ProjectMember(project_id=project.id, user_id=target.id)); db.commit()
    return success(project_payload(load_project(db, project.id))["members"], "Member added")

@router.delete("/{project_id}/members/{user_id}")
def remove_member(project_id: int, user_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = load_project(db, project_id)
    require_authorization(user, Action.MEMBER_MANAGE, project)
    if user_id == project.owner_id:
        raise HTTPException(status_code=400, detail="The project owner cannot be removed")
    membership = db.query(ProjectMember).filter_by(project_id=project.id, user_id=user_id).first()
    if membership is None:
        raise HTTPException(status_code=404, detail="Project membership not found")
    # Clear task assignments before removing membership, avoiding orphaned project assignees.
    db.query(Task).filter(Task.project_id == project.id, Task.assignee_id == user_id).update({Task.assignee_id: None}, synchronize_session=False)
    db.delete(membership); db.commit()
    return success({"removed_user_id": user_id}, "Member removed; their task assignments were cleared")
