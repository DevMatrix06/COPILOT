import yaml
from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.config import BASE_DIR
from backend.models import ApiUsage, GeminiLog
from backend.database import SessionLocal
from datetime import date

router = APIRouter(prefix="/settings", tags=["settings"])

CONFIG_DIR = BASE_DIR / "config"


@router.get("/")
def get_settings():
    settings_path = CONFIG_DIR / "settings.yaml"
    keywords_path = CONFIG_DIR / "keywords.yaml"
    evals_path = CONFIG_DIR / "evals.yaml"
    return {
        "settings": yaml.safe_load(settings_path.read_text()),
        "keywords": yaml.safe_load(keywords_path.read_text()),
        "evals": yaml.safe_load(evals_path.read_text()),
    }


class KeywordsUpdate(BaseModel):
    arxiv: list[str]
    semantic_scholar: list[str]


@router.put("/keywords")
def update_keywords(body: KeywordsUpdate):
    path = CONFIG_DIR / "keywords.yaml"
    data = {"arxiv": body.arxiv, "semantic_scholar": body.semantic_scholar}
    path.write_text(yaml.dump(data, default_flow_style=False))
    return {"message": "Keywords updated", "keywords": data}


@router.get("/api-usage")
def get_api_usage():
    db = SessionLocal()
    try:
        today = date.today().isoformat()
        usage = db.query(ApiUsage).filter(ApiUsage.date == today).first()
        history = db.query(ApiUsage).order_by(ApiUsage.date.desc()).limit(7).all()
        return {
            "today": {
                "date": today,
                "gemini_calls": usage.gemini_calls if usage else 0,
                "warn_sent": usage.warn_sent if usage else False,
            },
            "history": [
                {"date": u.date, "gemini_calls": u.gemini_calls}
                for u in history
            ],
            "limits": {
                "daily_limit": 1400,
                "warn_at": 1200,
            },
        }
    finally:
        db.close()


@router.get("/gemini-logs")
def get_gemini_logs(limit: int = 20):
    db = SessionLocal()
    try:
        logs = db.query(GeminiLog).order_by(GeminiLog.created_at.desc()).limit(limit).all()
        return [
            {
                "id": l.id,
                "task": l.task,
                "prompt_preview": l.prompt_preview,
                "response": l.response[:500],
                "model": l.model,
                "tokens_in": l.tokens_in,
                "tokens_out": l.tokens_out,
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ]
    finally:
        db.close()
