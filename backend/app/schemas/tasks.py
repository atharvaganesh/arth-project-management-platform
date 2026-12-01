from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from app.models.entities import TaskPriority, TaskStatus

class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(default="", max_length=10000)
    assignee_id: int | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: datetime | None = None

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=10000)
    assignee_id: int | None = None
    priority: TaskPriority | None = None
    status: TaskStatus | None = None
    due_date: datetime | None = None

class TaskOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    project_id: int
    project_owner_id: int
    title: str
    description: str
    created_by_id: int
    assignee_id: int | None
    creator_name: str
    assignee_name: str | None
    priority: TaskPriority
    status: TaskStatus
    due_date: datetime | None
    created_at: datetime
    updated_at: datetime
