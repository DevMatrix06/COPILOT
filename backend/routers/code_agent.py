from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from backend.database import get_db
from backend.models import CodeChangeRequest
from backend import aider_runner
from backend.context_selector import get_files_by_keywords

router = APIRouter(prefix="/code", tags=["code_agent"])


class ChangeRequest(BaseModel):
    description: str
    target_files: list[str] = []
    suggestion_id: int | None = None


class ApproveRequest(BaseModel):
    approved: bool


@router.get("/requests")
def list_requests(limit: int = 20, db: Session = Depends(get_db)):
    reqs = (
        db.query(CodeChangeRequest)
        .order_by(CodeChangeRequest.created_at.desc())
        .limit(limit)
        .all()
    )
    return [_serialize(r) for r in reqs]


@router.post("/requests")
def create_request(body: ChangeRequest, db: Session = Depends(get_db)):
    # Auto-suggest files if none provided
    files = body.target_files
    if not files:
        keywords = body.description.split()[:5]
        matches = get_files_by_keywords(keywords, limit=4)
        files = [rel for rel, _ in matches]

    req = CodeChangeRequest(
        description=body.description,
        status="pending",
        suggestion_id=body.suggestion_id,
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return {**_serialize(req), "suggested_files": files}


@router.post("/requests/{request_id}/approve")
def approve_request(
    request_id: int,
    body: ApproveRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    req = db.query(CodeChangeRequest).filter(CodeChangeRequest.id == request_id).first()
    if not req:
        raise HTTPException(404, "Request not found")
    if req.status != "pending":
        raise HTTPException(400, f"Request is already {req.status}")

    if not body.approved:
        req.status = "failed"
        req.aider_output = "Rejected by user."
        db.commit()
        return {"status": "rejected"}

    req.status = "approved"
    db.commit()

    # Run Aider in background
    background_tasks.add_task(
        aider_runner.run_code_change,
        request_id=request_id,
        description=req.description,
        target_files=[],
        db=db,
    )
    return {"status": "running", "request_id": request_id}


@router.get("/requests/{request_id}")
def get_request(request_id: int, db: Session = Depends(get_db)):
    req = db.query(CodeChangeRequest).filter(CodeChangeRequest.id == request_id).first()
    if not req:
        raise HTTPException(404, "Request not found")
    return _serialize(req)


def _serialize(r: CodeChangeRequest) -> dict:
    return {
        "id": r.id,
        "description": r.description,
        "branch_name": r.branch_name,
        "pr_url": r.pr_url,
        "pr_number": r.pr_number,
        "aider_output": r.aider_output,
        "status": r.status,
        "suggestion_id": r.suggestion_id,
        "created_at": r.created_at.isoformat(),
        "updated_at": r.updated_at.isoformat(),
    }
