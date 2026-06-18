"""
Picks files from the local repo clone that are relevant to a given task.
Never dumps the whole repo — selects by recency, keyword match, or explicit tag.
"""
from pathlib import Path
from backend.config import REPO_LOCAL_PATH, PROJECT_BRIEF_FILE, FORBIDDEN_FILES


MAX_FILES = 8
MAX_FILE_CHARS = 6000


def _is_forbidden(path: Path) -> bool:
    rel = str(path.relative_to(REPO_LOCAL_PATH))
    return any(rel.startswith(f) for f in FORBIDDEN_FILES)


def _read_truncated(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        if len(text) > MAX_FILE_CHARS:
            text = text[:MAX_FILE_CHARS] + f"\n... [truncated, {len(text)} chars total]"
        return text
    except Exception:
        return ""


def get_project_brief() -> str:
    brief_path = REPO_LOCAL_PATH / PROJECT_BRIEF_FILE
    if brief_path.exists():
        return _read_truncated(brief_path)
    return "[project_brief.md not found in repo]"


def get_recently_changed_files(limit: int = 5) -> list[tuple[str, str]]:
    """Returns [(relative_path, content), ...]"""
    import subprocess
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", "HEAD~5", "HEAD"],
            cwd=REPO_LOCAL_PATH,
            capture_output=True,
            text=True,
            timeout=15,
        )
        files = [f.strip() for f in result.stdout.splitlines() if f.strip()]
    except Exception:
        files = []

    out = []
    for rel in files[:limit]:
        path = REPO_LOCAL_PATH / rel
        if path.exists() and not _is_forbidden(path) and path.suffix in {
            ".py", ".md", ".yaml", ".yml", ".json", ".toml", ".txt", ".sh"
        }:
            out.append((rel, _read_truncated(path)))
    return out


def get_files_by_keywords(keywords: list[str], limit: int = 4) -> list[tuple[str, str]]:
    """Scans repo text files for keyword matches."""
    matches = []
    if not REPO_LOCAL_PATH.exists():
        return []
    for path in REPO_LOCAL_PATH.rglob("*"):
        if not path.is_file() or _is_forbidden(path):
            continue
        if path.suffix not in {".py", ".md", ".yaml", ".yml", ".json", ".toml", ".txt"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            if any(kw.lower() in text.lower() for kw in keywords):
                matches.append((str(path.relative_to(REPO_LOCAL_PATH)), text))
        except Exception:
            continue
        if len(matches) >= limit:
            break
    return [(rel, _read_truncated(REPO_LOCAL_PATH / rel)) for rel, _ in matches]


def build_context(task_description: str, extra_files: list[str] | None = None) -> str:
    """
    Assembles a context string for a Gemini prompt.
    Always includes project_brief.md + recently changed files + keyword matches.
    """
    sections = []

    brief = get_project_brief()
    sections.append(f"## project_brief.md\n{brief}")

    changed = get_recently_changed_files(limit=3)
    for rel, content in changed:
        sections.append(f"## {rel} (recently changed)\n{content}")

    # extract keywords from task description
    words = [w for w in task_description.lower().split() if len(w) > 4]
    kw_files = get_files_by_keywords(words[:5], limit=3)
    seen = {rel for rel, _ in changed}
    for rel, content in kw_files:
        if rel not in seen:
            sections.append(f"## {rel} (keyword match)\n{content}")

    if extra_files:
        for rel in extra_files:
            path = REPO_LOCAL_PATH / rel
            if path.exists() and not _is_forbidden(path):
                sections.append(f"## {rel} (explicitly requested)\n{_read_truncated(path)}")

    return "\n\n".join(sections)
