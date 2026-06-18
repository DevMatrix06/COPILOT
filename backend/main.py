from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from contextlib import asynccontextmanager

from backend.database import init_db, SessionLocal
from backend.routers import papers, progress, code_agent, evals, settings as settings_router
from backend.jobs.paper_scout import run_paper_scout
from backend.jobs.progress_judge import run_progress_judge


def _paper_scout_job():
    db = SessionLocal()
    try:
        result = run_paper_scout(db)
        print(f"[paper_scout] Done: {result}")
    except Exception as e:
        print(f"[paper_scout] Error: {e}")
    finally:
        db.close()


def _progress_judge_job():
    db = SessionLocal()
    try:
        result = run_progress_judge(db)
        print(f"[progress_judge] Done: {result}")
    except Exception as e:
        print(f"[progress_judge] Error: {e}")
    finally:
        db.close()


scheduler = BackgroundScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()

    from backend.seed import seed_if_empty
    seed_if_empty()

    # Nightly paper scout at 2am
    scheduler.add_job(_paper_scout_job, "cron", hour=2, minute=0, id="paper_scout")
    # Weekly progress judge on Monday 9am
    scheduler.add_job(_progress_judge_job, "cron", day_of_week="mon", hour=9, minute=0, id="progress_judge")
    scheduler.start()
    print("[copilot] Scheduler started. Paper scout: 2am nightly. Progress judge: Monday 9am.")

    yield

    scheduler.shutdown()


app = FastAPI(title="Capstone Copilot API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(papers.router)
app.include_router(progress.router)
app.include_router(code_agent.router)
app.include_router(evals.router)
app.include_router(settings_router.router)


@app.get("/")
def root():
    return {"status": "ok", "app": "Capstone Copilot", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}
