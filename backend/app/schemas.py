from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=150)
    password: str = Field(..., min_length=6, max_length=128)


class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class WorkflowSummary(BaseModel):
    id: str
    name: str
    node_count: int
    is_active: bool
    uploaded_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class WorkflowDetail(BaseModel):
    id: str
    name: str
    definition: Dict[str, Any]
    node_count: int
    is_active: bool
    uploaded_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class NodeDiff(BaseModel):
    added: List[str] = []
    removed: List[str] = []
    modified: List[str] = []


class WorkflowUploadResult(BaseModel):
    workflow_id: Optional[str] = None
    workflow_name: Optional[str] = None
    status: str
    errors: List[str] = []
    diff: Optional[NodeDiff] = None


class UploadResponse(BaseModel):
    results: List[WorkflowUploadResult]
    saved_count: int
    error_count: int
