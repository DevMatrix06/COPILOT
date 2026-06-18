# Capstone Copilot

A self-hosted research copilot for the SAE feature universality project. Monitors your GitHub research repo, scouts papers, judges progress, proposes code changes, and runs evals — all with your approval before any action executes.

---

## Requirements

- Windows 10/11
- Python 3.10+
- Node.js 18+
- Git in PATH
- Gemini API key (free tier)
- GitHub personal access token

---

## Setup (Windows)

### 1. Clone this repo and enter it

```bat
cd d:\Projects\Capstone_Copilot
```

### 2. Create your `.env` file

```bat
copy .env.example .env
```

Open `.env` and fill in:

```
GEMINI_API_KEY=your_key_here
GITHUB_TOKEN=ghp_your_token_here
GITHUB_REPO=yourusername/your-research-repo
```

**GitHub token scopes needed:** `repo` (full) — needed for reading commits, creating PRs, posting comments.

To create one: GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token → select `repo`.

### 3. Install backend dependencies

```bat
cd backend
.venv\Scripts\activate
pip install -r requirements.txt
```

Or if you haven't installed yet:

```bat
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install fastapi uvicorn sqlalchemy httpx apscheduler python-dotenv pyyaml
pip install aider-chat   # for the code agent
```

### 4. Install frontend dependencies

```bat
cd frontend
npm install
```

### 5. Run everything

From the project root:

```bat
run.bat
```

This opens two terminal windows:
- Backend at `http://127.0.0.1:8000`
- Frontend at `http://localhost:5173`

Open `http://localhost:5173` in your browser.

---

## Adding `project_brief.md` to your research repo

1. Copy `project_brief_template.md` to your research repo root as `project_brief.md`
2. Fill in your institution, name, supervisor, and any updates to the milestones or hypotheses
3. Commit it to your repo's main branch
4. On first copilot startup, it will clone your repo and read this file

The copilot reads `project_brief.md` before every agent action. It can only be modified via PRs — never directly.

---

## How scheduled jobs work

| Job | Schedule | What it does |
|-----|----------|-------------|
| Paper Scout | Every night at 2:00 AM | Queries arXiv + Semantic Scholar, dedupes, scores with Gemini, sets scoop alerts |
| Progress Judge | Every Monday at 9:00 AM | Pulls commits + PRs + evals, generates milestone status + suggestions |

You can also trigger both manually from the dashboard.

---

## Phases overview

| Phase | Feature | Status |
|-------|---------|--------|
| 1 | Paper Scout | ✅ Built |
| 2 | Progress Judge | ✅ Built |
| 3 | Code Change Agent (Aider) | ✅ Built |
| 4 | Eval Runner | ✅ Built |
| 5 | Dashboard | ✅ Built |

---

## Eval scripts

Placeholder eval scripts are in `research_repo_evals/`. Copy these to your research repo under `evals/` and replace the placeholder logic with your real implementation.

Each script:
- Accepts `--output /path/to/metrics.json`
- Writes a JSON dict of metric name → float value

For GPU evals (scale universality), download the Kaggle notebook from the Evals panel, run it on Kaggle, and upload the result JSON through the dashboard.

---

## Guardrails

- All repo writes go through PRs — never direct pushes to main
- Aider will never touch: `project_brief.md`, `.github/`, or the copilot's own code
- Every Gemini output is stored in SQLite (Settings → Audit Log)
- Daily API call counter with warning at 1,200 / 1,400 calls
- No action executes without you clicking Approve in the dashboard

---

## Project structure

```
Capstone_Copilot/
├── backend/
│   ├── main.py              # FastAPI app + scheduler
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # DB setup
│   ├── config.py            # Settings loader
│   ├── gemini.py            # Gemini API client
│   ├── github_client.py     # GitHub API + git ops
│   ├── context_selector.py  # Smart context picker
│   ├── aider_runner.py      # Aider subprocess runner
│   ├── seed.py              # DB seed data
│   ├── jobs/
│   │   ├── paper_scout.py
│   │   ├── progress_judge.py
│   │   └── eval_runner.py
│   └── routers/
│       ├── papers.py
│       ├── progress.py
│       ├── code_agent.py
│       ├── evals.py
│       └── settings.py
├── frontend/
│   └── src/
│       ├── App.jsx
│       ├── api.js
│       └── components/
│           ├── Dashboard.jsx
│           ├── PaperFeed.jsx
│           ├── ProgressReport.jsx
│           ├── CodeAgent.jsx
│           ├── EvalPanel.jsx
│           ├── Settings.jsx
│           └── MetricCards.jsx
├── config/
│   ├── settings.yaml
│   ├── keywords.yaml
│   └── evals.yaml
├── research_repo_evals/     # Copy these to your research repo as evals/
├── project_brief_template.md
├── .env.example
├── .gitignore
└── run.bat
```
