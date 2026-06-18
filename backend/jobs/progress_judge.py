"""
Weekly job: pulls commit history, merged PRs, latest eval results, and project brief.
Gemini generates a progress report with milestone statuses and up to 3 suggestions.
"""
from datetime import datetime
from sqlalchemy.orm import Session
from backend.models import ProgressReport, Suggestion, EvalRun
from backend.gemini import call_gemini_json
from backend.context_selector import get_project_brief
from backend import github_client


MILESTONE_IDS = [
    "literature_review",
    "feature_matching_impl",
    "pythia_experiments",
    "hyperparameter_ablation",
    "gemma_scope_experiments",
    "writeup",
]

MILESTONES_DESC = """
1. Literature review & environment setup (target: 2026-07-15)
2. Implement feature matching algorithms (greedy + optimal assignment) (target: 2026-08-31)
3. Initial experiments: Pythia SAE pairs (target: 2026-10-15)
4. Hyperparameter ablation study (target: 2026-11-30)
5. Gemma Scope scale experiments (target: 2027-01-15)
6. Write-up, evaluation, and submission (target: 2027-02-28)
"""


def _get_eval_summary(db: Session) -> str:
    recent = db.query(EvalRun).order_by(EvalRun.created_at.desc()).limit(5).all()
    if not recent:
        return "No eval runs recorded yet."
    lines = []
    for r in recent:
        lines.append(
            f"- [{r.eval_name}] branch={r.branch} status={r.status} "
            f"metrics={r.metrics} delta={r.metric_deltas}"
        )
    return "\n".join(lines)


def run_progress_judge(db: Session) -> dict:
    brief = get_project_brief()

    try:
        commits = github_client.get_recent_commits(limit=30)
        commit_text = "\n".join(
            f"- {c['date'][:10]} {c['author']}: {c['subject']}" for c in commits
        )
    except Exception as e:
        commit_text = f"[Could not fetch commits: {e}]"

    try:
        merged_prs = github_client.get_merged_prs(limit=10)
        pr_text = "\n".join(
            f"- PR #{p['number']}: {p['title']} (merged {p['merged_at'][:10]})"
            for p in merged_prs
        )
    except Exception as e:
        pr_text = f"[Could not fetch PRs: {e}]"

    eval_summary = _get_eval_summary(db)
    today = datetime.utcnow().strftime("%Y-%m-%d")

    prompt = f"""You are a senior research supervisor reviewing a PhD/final-year project.
Today is {today}. Analyse the evidence below and produce a structured JSON progress report.

PROJECT BRIEF:
{brief[:2000]}

MILESTONES:
{MILESTONES_DESC}

RECENT COMMITS (last 30):
{commit_text[:1500]}

MERGED PRs:
{pr_text[:500]}

RECENT EVAL RESULTS:
{eval_summary}

Respond with valid JSON only:
{{
  "overall_status": "on_track" | "drifting" | "blocked",
  "milestone_statuses": {{
    "literature_review": "on_track" | "drifting" | "blocked" | "complete",
    "feature_matching_impl": "...",
    "pythia_experiments": "...",
    "hyperparameter_ablation": "...",
    "gemma_scope_experiments": "...",
    "writeup": "..."
  }},
  "evidence": "2-3 sentence summary of what the evidence shows",
  "suggestions": [
    {{
      "text": "short action title",
      "reasoning": "1-2 sentences explaining why",
      "triggering_refs": "paper title or eval result that triggered this, or empty string"
    }}
  ]
}}

Produce at most 3 suggestions. Focus on concrete, actionable items.
"""
    result = call_gemini_json(prompt, task="progress_judge", db=db)

    report = ProgressReport(
        raw_response=str(result),
        milestone_statuses=result.get("milestone_statuses", {}),
        suggestions=result.get("suggestions", []),
        overall_status=result.get("overall_status", "drifting"),
    )
    db.add(report)
    db.flush()

    for s in result.get("suggestions", []):
        suggestion = Suggestion(
            report_id=report.id,
            text=s.get("text", ""),
            reasoning=s.get("reasoning", ""),
            triggering_refs=s.get("triggering_refs", ""),
        )
        db.add(suggestion)

    db.commit()
    return {"report_id": report.id, "overall_status": report.overall_status}
