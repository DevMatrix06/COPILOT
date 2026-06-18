"""
Seeds SQLite with 3 fake papers and 2 fake experiment runs on first launch.
"""
from datetime import datetime
from backend.database import SessionLocal
from backend.models import Paper, EvalRun, ProgressReport, Suggestion


FAKE_PAPERS = [
    {
        "arxiv_id": "2401.00001",
        "title": "Universal Features in Sparse Autoencoders Across Language Models",
        "authors": "Alice Chen, Bob Smith, Carol Davis",
        "abstract": (
            "We investigate whether sparse autoencoders (SAEs) trained independently on "
            "different large language models learn similar latent features. Using cosine "
            "similarity and optimal-assignment matching, we find strong evidence for "
            "universal features across Pythia model checkpoints at the same scale."
        ),
        "url": "https://arxiv.org/abs/2401.00001",
        "published_date": "2024-01-05",
        "source": "arxiv",
        "summary": (
            "This paper studies cross-model feature universality in SAEs trained on Pythia models. "
            "They introduce an optimal-assignment matching approach and show 42% of features are "
            "universal across model pairs. Their results suggest universality increases with training duration."
        ),
        "relevance_score": 0.95,
        "scoop_alert": True,
        "scoop_reason": "Directly overlaps Contribution 1: optimal-assignment matching for SAE features",
        "status": "unread",
    },
    {
        "arxiv_id": "2403.00042",
        "title": "Crosscoders: Scaling Dictionary Learning Across Model Checkpoints",
        "authors": "David Lee, Emily Wang",
        "abstract": (
            "Crosscoders extend standard sparse autoencoders to train jointly on activations from "
            "multiple model checkpoints. We show this produces cleaner, more universal features "
            "than independently trained SAEs, with improved reconstruction loss."
        ),
        "url": "https://arxiv.org/abs/2403.00042",
        "published_date": "2024-03-12",
        "source": "arxiv",
        "summary": (
            "Proposes joint SAE training across multiple model checkpoints (crosscoders). "
            "Achieves better feature universality than independent training. "
            "Evaluated on Pythia 70M–410M scale range."
        ),
        "relevance_score": 0.88,
        "scoop_alert": False,
        "scoop_reason": "",
        "status": "cite_later",
    },
    {
        "arxiv_id": "2405.00123",
        "title": "Representation Similarity Metrics for Evaluating Neural Network Features",
        "authors": "Frank Kim, Grace Liu",
        "abstract": (
            "We survey and compare metrics for measuring representation similarity between neural "
            "networks: CKA, SVCCA, RSA, and optimal transport distances. We find that metric "
            "choice significantly impacts conclusions about network similarity."
        ),
        "url": "https://arxiv.org/abs/2405.00123",
        "published_date": "2024-05-01",
        "source": "semantic_scholar",
        "summary": (
            "Comprehensive comparison of 6 representation similarity metrics across architectures. "
            "Optimal transport distance is found most robust to network width. "
            "Directly relevant for choosing the right metric in our universality score."
        ),
        "relevance_score": 0.72,
        "scoop_alert": False,
        "scoop_reason": "",
        "status": "unread",
    },
]

FAKE_EVAL_RUNS = [
    {
        "eval_id": "feature_matching",
        "eval_name": "Feature Matching Accuracy",
        "branch": "main",
        "pr_number": None,
        "metrics": {"matching_accuracy": 0.58, "n_features_matched": 256},
        "metric_deltas": None,
        "status": "success",
        "output": "Ran greedy baseline on Pythia-70M vs Pythia-160M. Accuracy: 0.58.",
        "mode": "local",
    },
    {
        "eval_id": "universality_score",
        "eval_name": "Universality Score",
        "branch": "main",
        "pr_number": None,
        "metrics": {"universality_score": 0.61, "threshold_0.5": 0.38, "threshold_0.8": 0.19},
        "metric_deltas": None,
        "status": "success",
        "output": "Universality score 0.61 on Pythia-70M/160M pair with 512-feature SAEs.",
        "mode": "local",
    },
]

FAKE_REPORT = {
    "overall_status": "on_track",
    "milestone_statuses": {
        "literature_review": "on_track",
        "feature_matching_impl": "on_track",
        "pythia_experiments": "not_started",
        "hyperparameter_ablation": "not_started",
        "gemma_scope_experiments": "not_started",
        "writeup": "not_started",
    },
    "evidence": (
        "Recent commits show active work on the feature matching module. "
        "Literature review appears substantially complete based on added references. "
        "On track for the July 2026 milestone."
    ),
    "suggestions": [
        {
            "text": "Add unit tests for the optimal-assignment matcher",
            "reasoning": "The matching algorithm is a core contribution; untested code is high risk before the ablation study.",
            "triggering_refs": "Feature Matching Accuracy eval: 0.58 baseline",
        },
        {
            "text": "Download and cache Pythia-160M SAE weights for offline use",
            "reasoning": "Next milestone requires Pythia experiments; having weights locally prevents bandwidth delays.",
            "triggering_refs": "",
        },
    ],
}


def seed_if_empty():
    db = SessionLocal()
    try:
        if db.query(Paper).count() > 0:
            return  # already seeded

        for p in FAKE_PAPERS:
            db.add(Paper(**p))

        for r in FAKE_EVAL_RUNS:
            db.add(EvalRun(**r))

        report = ProgressReport(
            raw_response=str(FAKE_REPORT),
            milestone_statuses=FAKE_REPORT["milestone_statuses"],
            suggestions=FAKE_REPORT["suggestions"],
            overall_status=FAKE_REPORT["overall_status"],
        )
        db.add(report)
        db.flush()

        for s in FAKE_REPORT["suggestions"]:
            db.add(Suggestion(
                report_id=report.id,
                text=s["text"],
                reasoning=s["reasoning"],
                triggering_refs=s.get("triggering_refs", ""),
            ))

        db.commit()
        print("[seed] Database seeded with 3 papers, 2 eval runs, 1 progress report.")
    except Exception as e:
        db.rollback()
        print(f"[seed] Error during seeding: {e}")
    finally:
        db.close()
