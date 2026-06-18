import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent.parent
CONFIG_DIR = BASE_DIR / "config"


def _load_yaml(filename: str) -> dict:
    with open(CONFIG_DIR / filename) as f:
        return yaml.safe_load(f)


settings = _load_yaml("settings.yaml")
keywords = _load_yaml("keywords.yaml")
evals_config = _load_yaml("evals.yaml")

GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPO: str = os.getenv("GITHUB_REPO", "")

GROQ_MODEL: str = settings["groq"]["model"]
DAILY_CALL_LIMIT: int = settings["groq"]["daily_call_limit"]
WARN_AT: int = settings["groq"]["warn_at"]

REPO_LOCAL_PATH: Path = Path(settings["repo"]["local_path"])
REPO_BRANCH: str = settings["repo"]["branch"]
PROJECT_BRIEF_FILE: str = settings["repo"]["project_brief"]

FORBIDDEN_FILES: list[str] = settings["aider"]["forbidden_files"]
AIDER_MAX_RETRIES: int = settings["aider"]["max_retries"]
AIDER_TIMEOUT: int = settings["aider"]["timeout_seconds"]
