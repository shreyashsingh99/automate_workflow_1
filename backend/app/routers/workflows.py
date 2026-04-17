import json
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.models import User, Workflow
from app.schemas import (
    NodeDiff,
    UploadResponse,
    WorkflowDetail,
    WorkflowSummary,
    WorkflowUploadResult,
)
from app.services.validator import compute_diff, validate_workflow

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.post("/upload", response_model=UploadResponse)
async def upload_workflows(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    results: List[WorkflowUploadResult] = []

    for file in files:
        if file.content_type and file.content_type not in (
            "application/json",
            "text/json",
            "application/octet-stream",
        ):
            results.append(
                WorkflowUploadResult(
                    workflow_name=file.filename,
                    status="error",
                    errors=[f"Invalid content type '{file.content_type}'. Expected application/json"],
                )
            )
            continue

        content = await file.read()

        if len(content) > settings.MAX_UPLOAD_SIZE_BYTES:
            results.append(
                WorkflowUploadResult(
                    workflow_name=file.filename,
                    status="error",
                    errors=[f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE_BYTES // (1024*1024)} MB"],
                )
            )
            continue

        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            results.append(
                WorkflowUploadResult(
                    workflow_name=file.filename,
                    status="error",
                    errors=[f"Invalid JSON: {str(e)}"],
                )
            )
            continue

        workflows_list = data if isinstance(data, list) else [data]

        for wf_data in workflows_list:
            if not isinstance(wf_data, dict):
                results.append(
                    WorkflowUploadResult(
                        status="error",
                        errors=["Each workflow must be a JSON object"],
                    )
                )
                continue

            errors = validate_workflow(wf_data)

            wf_id = str(wf_data.get("id", ""))
            wf_name = wf_data.get("name", "")

            if errors:
                results.append(
                    WorkflowUploadResult(
                        workflow_id=wf_id or None,
                        workflow_name=wf_name or None,
                        status="error",
                        errors=errors,
                    )
                )
                continue

            existing = db.query(Workflow).filter(Workflow.id == wf_id).first()
            diff_result = None

            if existing:
                old_def = existing.get_definition()
                diff_data = compute_diff(old_def, wf_data)
                diff_result = NodeDiff(**diff_data)

                existing.previous_definition = existing.definition
                existing.name = wf_name
                existing.definition = json.dumps(wf_data)
                existing.node_count = len(wf_data.get("nodes", []))
                existing.is_active = wf_data.get("active", True)
                existing.updated_at = datetime.now(timezone.utc)
                existing.uploaded_by = current_user.id
                result_status = "updated"
            else:
                workflow = Workflow(
                    id=wf_id,
                    name=wf_name,
                    definition=json.dumps(wf_data),
                    node_count=len(wf_data.get("nodes", [])),
                    is_active=wf_data.get("active", True),
                    uploaded_by=current_user.id,
                )
                db.add(workflow)
                result_status = "saved"

            db.commit()

            results.append(
                WorkflowUploadResult(
                    workflow_id=wf_id,
                    workflow_name=wf_name,
                    status=result_status,
                    diff=diff_result,
                )
            )

    saved = sum(1 for r in results if r.status in ("saved", "updated"))
    errored = sum(1 for r in results if r.status == "error")
    return UploadResponse(results=results, saved_count=saved, error_count=errored)


@router.get("", response_model=List[WorkflowSummary])
def list_workflows(
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Workflow)
    if search:
        query = query.filter(Workflow.name.ilike(f"%{search}%"))
    return query.order_by(Workflow.updated_at.desc()).all()


@router.get("/{workflow_id}", response_model=WorkflowDetail)
def get_workflow(
    workflow_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

    return WorkflowDetail(
        id=workflow.id,
        name=workflow.name,
        definition=workflow.get_definition(),
        node_count=workflow.node_count,
        is_active=workflow.is_active,
        uploaded_at=workflow.uploaded_at,
        updated_at=workflow.updated_at,
    )


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workflow(
    workflow_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    db.delete(workflow)
    db.commit()
