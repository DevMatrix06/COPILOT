from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from backend.database import get_db
from backend.models import ProgressReport, Suggestion
from backend.jobs.progress_judge import run_progress_judge
from backend import github_client

router = APIRouter(prefix="/progress", tags=["progress"])


class SuggestionDecision(BaseModel):
    decision: str  # accepted|rejected


@router.get("/reports")
def list_reports(limit: int = 10, db: Session = Depends(get_db)):
    reports = (
        db.query(ProgressReport)
        .order_by(ProgressReport.created_at.desc())
        .limit(limit)
        .all()
    )
    return [_serialize_report(r, db) for r in reports]


@router.get("/reports/latest")
def latest_report(db: Session = Depends(get_db)):
    report = (
        db.query(ProgressReport)
        .order_by(ProgressReport.created_at.desc())
        .first()
    )
    if not report:
        return None
    return _serialize_report(report, db)


@router.post("/run")
def trigger_progress_judge(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    background_tasks.add_task(run_progress_judge, db)
    return {"message": "Progress judge started in background"}


@router.patch("/suggestions/{suggestion_id}")
def decide_suggestion(
    suggestion_id: int,
    body: SuggestionDecision,
    db: Session = Depends(get_db),
):
    suggestion = db.query(Suggestion).filter(Suggestion.id == suggestion_id).first()
    if not suggestion:
        raise HTTPException(404, "Suggestion not found")
    if body.decision not in {"accepted", "rejected"}:
        raise HTTPException(400, "Decision must be 'accepted' or 'rejected'")

    suggestion.decision = body.decision
    db.commit()

    if body.decision == "accepted":
        from datetime import datetime
        entry = (
            f"Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n"
            f"Suggestion: {suggestion.text}\n"
            f"Reasoning: {suggestion.reasoning}\n"
            f"Refs: {suggestion.triggering_refs or 'none'}"
        )
        try:
            pr_url = github_client.append_to_decisions_log(entry)
            return {"decision": "accepted", "pr_url": pr_url}
        except Exception as e:
            return {"decision": "accepted", "warning": str(e)}

    return {"decision": "rejected"}


def _serialize_report(r: ProgressReport, db: Session) -> dict:
    suggestions = db.query(Suggestion).filter(Suggestion.report_id == r.id).all()
    return {
        "id": r.id,
        "created_at": r.created_at.isoformat(),
        "overall_status": r.overall_status,
        "milestone_statuses": r.milestone_statuses,
        "evidence": r.raw_response,
        "suggestions": [
            {
                "id": s.id,
                "text": s.text,
                "reasoning": s.reasoning,
                "triggering_refs": s.triggering_refs,
                "decision": s.decision,
            }
            for s in suggestions
        ],
    }
