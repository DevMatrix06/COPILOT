from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from backend.database import get_db
from backend.models import Paper
from backend.jobs.paper_scout import run_paper_scout

router = APIRouter(prefix="/papers", tags=["papers"])


class PaperStatusUpdate(BaseModel):
    status: str  # read|cite_later|irrelevant|unread


@router.get("/")
def list_papers(
    status: str | None = None,
    scoop_only: bool = False,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    q = db.query(Paper)
    if status:
        q = q.filter(Paper.status == status)
    if scoop_only:
        q = q.filter(Paper.scoop_alert == True)
    q = q.order_by(Paper.scoop_alert.desc(), Paper.created_at.desc())
    total = q.count()
    papers = q.offset(offset).limit(limit).all()
    return {
        "total": total,
        "papers": [_serialize(p) for p in papers],
    }


@router.patch("/{paper_id}/status")
def update_status(paper_id: int, body: PaperStatusUpdate, db: Session = Depends(get_db)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(404, "Paper not found")
    allowed = {"read", "cite_later", "irrelevant", "unread"}
    if body.status not in allowed:
        raise HTTPException(400, f"Status must be one of {allowed}")
    paper.status = body.status
    db.commit()
    return _serialize(paper)


@router.delete("/irrelevant-cleanup")
def cleanup_irrelevant(db: Session = Depends(get_db)):
    """One-time cleanup: delete papers with relevance_score == 0.0 and no scoop alert."""
    deleted = (
        db.query(Paper)
        .filter(Paper.relevance_score == 0.0, Paper.scoop_alert == False)
        .delete(synchronize_session=False)
    )
    db.commit()
    return {"deleted": deleted}


@router.post("/scout")
def trigger_scout(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Manually trigger the paper scout job."""
    background_tasks.add_task(run_paper_scout, db)
    return {"message": "Paper scout started in background"}


@router.get("/stats")
def paper_stats(db: Session = Depends(get_db)):
    total = db.query(Paper).count()
    unread = db.query(Paper).filter(Paper.status == "unread").count()
    scoops = db.query(Paper).filter(Paper.scoop_alert == True).count()
    return {"total": total, "unread": unread, "scoop_alerts": scoops}


def _serialize(p: Paper) -> dict:
    return {
        "id": p.id,
        "arxiv_id": p.arxiv_id,
        "title": p.title,
        "authors": p.authors,
        "abstract": p.abstract,
        "url": p.url,
        "published_date": p.published_date,
        "source": p.source,
        "summary": p.summary,
        "relevance_score": p.relevance_score,
        "scoop_alert": p.scoop_alert,
        "scoop_reason": p.scoop_reason,
        "status": p.status,
        "created_at": p.created_at.isoformat(),
    }
