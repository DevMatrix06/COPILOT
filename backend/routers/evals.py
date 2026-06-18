from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from backend.database import get_db
from backend.models import EvalRun
from backend.jobs.eval_runner import run_evals_for_pr, generate_kaggle_notebook, run_local_eval
from backend.config import evals_config

router = APIRouter(prefix="/evals", tags=["evals"])


class ManualEvalRun(BaseModel):
    eval_id: str
    branch: str = "main"
    pr_number: int | None = None


class KaggleResultUpload(BaseModel):
    eval_id: str
    branch: str
    pr_number: int | None = None
    metrics: dict


@router.get("/configs")
def list_eval_configs():
    return evals_config.get("evals", [])


@router.get("/runs")
def list_runs(limit: int = 20, db: Session = Depends(get_db)):
    runs = db.query(EvalRun).order_by(EvalRun.created_at.desc()).limit(limit).all()
    return [_serialize(r) for r in runs]


@router.get("/runs/latest-metrics")
def latest_metrics(db: Session = Depends(get_db)):
    """Returns the latest successful metric value for each eval."""
    result = {}
    for ev in evals_config.get("evals", []):
        run = (
            db.query(EvalRun)
            .filter(EvalRun.eval_id == ev["id"], EvalRun.status == "success")
            .order_by(EvalRun.created_at.desc())
            .first()
        )
        if run:
            result[ev["id"]] = {
                "metric_key": ev.get("metric_key"),
                "value": run.metrics.get(ev.get("metric_key")),
                "branch": run.branch,
                "date": run.created_at.isoformat(),
            }
    return result


@router.post("/run")
def trigger_eval(body: ManualEvalRun, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    cfg = next((e for e in evals_config.get("evals", []) if e["id"] == body.eval_id), None)
    if not cfg:
        raise HTTPException(404, f"Eval '{body.eval_id}' not found in config")
    if cfg.get("mode") == "kaggle":
        raise HTTPException(400, "Use /evals/kaggle-notebook to generate notebook for Kaggle evals")

    background_tasks.add_task(run_local_eval, cfg, body.branch, body.pr_number, db)
    return {"message": f"Eval '{body.eval_id}' started on branch '{body.branch}'"}


@router.get("/kaggle-notebook/{eval_id}")
def get_kaggle_notebook(eval_id: str):
    cfg = next((e for e in evals_config.get("evals", []) if e["id"] == eval_id), None)
    if not cfg:
        raise HTTPException(404, f"Eval '{eval_id}' not found")
    notebook_json = generate_kaggle_notebook(cfg)
    return {"notebook": notebook_json, "filename": f"{eval_id}_notebook.ipynb"}


@router.post("/kaggle-results")
def upload_kaggle_results(body: KaggleResultUpload, db: Session = Depends(get_db)):
    """Endpoint for uploading results from a manually-run Kaggle notebook."""
    from backend.jobs.eval_runner import _get_baseline_metrics, _compute_deltas, _post_pr_comment
    from backend.config import evals_config

    cfg = next((e for e in evals_config.get("evals", []) if e["id"] == body.eval_id), None)
    baseline = _get_baseline_metrics(body.eval_id, db)
    deltas = _compute_deltas(body.metrics, baseline)

    run = EvalRun(
        eval_id=body.eval_id,
        eval_name=cfg["name"] if cfg else body.eval_id,
        branch=body.branch,
        pr_number=body.pr_number,
        metrics=body.metrics,
        metric_deltas=deltas,
        status="success",
        mode="kaggle",
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    if body.pr_number and deltas and cfg:
        _post_pr_comment(body.pr_number, cfg, body.metrics, deltas)

    return _serialize(run)


def _serialize(r: EvalRun) -> dict:
    return {
        "id": r.id,
        "eval_id": r.eval_id,
        "eval_name": r.eval_name,
        "branch": r.branch,
        "pr_number": r.pr_number,
        "metrics": r.metrics,
        "metric_deltas": r.metric_deltas,
        "status": r.status,
        "output": r.output,
        "mode": r.mode,
        "created_at": r.created_at.isoformat(),
    }
