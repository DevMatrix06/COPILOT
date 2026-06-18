from datetime import datetime
from sqlalchemy import String, Float, Integer, Boolean, Text, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base


class Paper(Base):
    __tablename__ = "papers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    arxiv_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(512))
    authors: Mapped[str] = mapped_column(String(1024))
    abstract: Mapped[str] = mapped_column(Text)
    url: Mapped[str] = mapped_column(String(512))
    published_date: Mapped[str] = mapped_column(String(32))
    source: Mapped[str] = mapped_column(String(32))  # arxiv | semantic_scholar
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    relevance_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    scoop_alert: Mapped[bool] = mapped_column(Boolean, default=False)
    scoop_reason: Mapped[str | None] = mapped_column(String(512), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="unread")  # unread|read|cite_later|irrelevant
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ProgressReport(Base):
    __tablename__ = "progress_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    raw_response: Mapped[str] = mapped_column(Text)
    milestone_statuses: Mapped[dict] = mapped_column(JSON)  # {milestone_id: status}
    suggestions: Mapped[list] = mapped_column(JSON)          # list of suggestion dicts
    overall_status: Mapped[str] = mapped_column(String(32))  # on_track|drifting|blocked


class Suggestion(Base):
    __tablename__ = "suggestions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    report_id: Mapped[int] = mapped_column(Integer, index=True)
    text: Mapped[str] = mapped_column(Text)
    reasoning: Mapped[str] = mapped_column(Text)
    triggering_refs: Mapped[str | None] = mapped_column(Text, nullable=True)
    decision: Mapped[str] = mapped_column(String(16), default="pending")  # pending|accepted|rejected
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class CodeChangeRequest(Base):
    __tablename__ = "code_change_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    description: Mapped[str] = mapped_column(Text)
    branch_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    pr_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    pr_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    aider_output: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    # pending|approved|running|success|failed
    suggestion_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class EvalRun(Base):
    __tablename__ = "eval_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    eval_id: Mapped[str] = mapped_column(String(64))
    eval_name: Mapped[str] = mapped_column(String(128))
    branch: Mapped[str] = mapped_column(String(128), default="main")
    pr_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    metrics: Mapped[dict] = mapped_column(JSON)
    metric_deltas: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="running")  # running|success|failed
    output: Mapped[str | None] = mapped_column(Text, nullable=True)
    mode: Mapped[str] = mapped_column(String(16), default="local")  # local|kaggle
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class GeminiLog(Base):
    __tablename__ = "gemini_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    task: Mapped[str] = mapped_column(String(128))
    prompt_preview: Mapped[str] = mapped_column(Text)
    response: Mapped[str] = mapped_column(Text)
    model: Mapped[str] = mapped_column(String(64))
    tokens_in: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tokens_out: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ApiUsage(Base):
    __tablename__ = "api_usage"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    date: Mapped[str] = mapped_column(String(16), unique=True, index=True)  # YYYY-MM-DD
    gemini_calls: Mapped[int] = mapped_column(Integer, default=0)
    warn_sent: Mapped[bool] = mapped_column(Boolean, default=False)
