from pydantic import BaseModel
from typing import Optional, Dict, Any

class ResearchRequest(BaseModel):
    query: str

class TaskResponse(BaseModel):
    task_id: str

class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    error: Optional[str] = None

class ResearchResultResponse(BaseModel):
    task_id: str
    status: str
    result: Optional[str] = None
