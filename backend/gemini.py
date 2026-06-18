import httpx
import json
from datetime import date
from sqlalchemy.orm import Session
from backend.config import GROQ_API_KEY, GROQ_MODEL, DAILY_CALL_LIMIT, WARN_AT
from backend.models import GeminiLog, ApiUsage


GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def _get_or_create_usage(db: Session) -> ApiUsage:
    today = date.today().isoformat()
    usage = db.query(ApiUsage).filter(ApiUsage.date == today).first()
    if not usage:
        usage = ApiUsage(date=today, gemini_calls=0)
        db.add(usage)
        db.commit()
        db.refresh(usage)
    return usage


def check_limit(db: Session) -> tuple[bool, str]:
    usage = _get_or_create_usage(db)
    if usage.gemini_calls >= DAILY_CALL_LIMIT:
        return False, f"Daily call limit reached ({DAILY_CALL_LIMIT} calls). Try again tomorrow."
    if usage.gemini_calls >= WARN_AT and not usage.warn_sent:
        usage.warn_sent = True
        db.commit()
        return True, f"WARNING: {usage.gemini_calls}/{DAILY_CALL_LIMIT} LLM calls used today."
    return True, ""


def call_gemini(prompt: str, task: str, db: Session, system: str = "") -> str:
    ok, msg = check_limit(db)
    if not ok:
        raise RuntimeError(msg)

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": 0.3,
    }

    with httpx.Client(timeout=60.0) as client:
        resp = client.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

    text = data["choices"][0]["message"]["content"]
    usage_meta = data.get("usage", {})

    log = GeminiLog(
        task=task,
        prompt_preview=prompt[:500],
        response=text,
        model=GROQ_MODEL,
        tokens_in=usage_meta.get("prompt_tokens"),
        tokens_out=usage_meta.get("completion_tokens"),
    )
    db.add(log)

    usage = _get_or_create_usage(db)
    usage.gemini_calls += 1
    db.commit()

    if msg:
        print(f"[LLM] {msg}")

    return text


def call_gemini_json(prompt: str, task: str, db: Session, system: str = "") -> dict:
    raw = call_gemini(prompt, task, db, system)
    cleaned = raw.strip()

    # Strip markdown code fences
    if "```" in cleaned:
        parts = cleaned.split("```")
        for part in parts:
            part = part.strip()
            if part.startswith("json"):
                part = part[4:].strip()
            try:
                return json.loads(part)
            except json.JSONDecodeError:
                continue

    # Find the first {...} block in the response
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(cleaned[start:end + 1])
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not parse JSON from LLM response: {cleaned[:200]}")
