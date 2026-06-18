"""
Runs Aider non-interactively as a subprocess.
Never touches main, project_brief.md, .github/, or copilot code.
Max 1 retry on failure.
"""
import subprocess
import shutil
from pathlib import Path
from backend.config import (
    REPO_LOCAL_PATH, GROQ_API_KEY, GROQ_MODEL,
    FORBIDDEN_FILES, AIDER_MAX_RETRIES, AIDER_TIMEOUT,
)
from backend import github_client


def _aider_available() -> bool:
    return shutil.which("aider") is not None


def _run_aider_once(instruction: str, files: list[str]) -> tuple[bool, str]:
    if not _aider_available():
        return False, "aider not found in PATH. Run: pip install aider-chat"

    cmd = [
        "aider",
        "--model", f"groq/{GROQ_MODEL}",
        "--api-key", f"groq={GROQ_API_KEY}",
        "--yes",
        "--no-auto-commits",
        "--message", instruction,
    ] + files

    result = subprocess.run(
        cmd,
        cwd=REPO_LOCAL_PATH,
        capture_output=True,
        text=True,
        timeout=AIDER_TIMEOUT,
        env={**__import__("os").environ, "GROQ_API_KEY": GROQ_API_KEY},
    )
    combined = result.stdout + "\n" + result.stderr
    success = result.returncode == 0
    return success, combined


def run_code_change(
    request_id: int,
    description: str,
    target_files: list[str],
    db,
) -> dict:
    from backend.models import CodeChangeRequest
    from datetime import datetime

    req = db.query(CodeChangeRequest).filter(CodeChangeRequest.id == request_id).first()
    if not req:
        raise ValueError(f"CodeChangeRequest {request_id} not found")

    # Validate no forbidden files
    for f in target_files:
        for forbidden in FORBIDDEN_FILES:
            if f.startswith(forbidden):
                req.status = "failed"
                req.aider_output = f"Blocked: {f} is a forbidden file."
                db.commit()
                return {"success": False, "output": req.aider_output}

    branch = f"copilot/change-{request_id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    req.branch_name = branch
    req.status = "running"
    db.commit()

    try:
        github_client.create_branch(branch)
    except Exception as e:
        req.status = "failed"
        req.aider_output = f"Failed to create branch: {e}"
        db.commit()
        return {"success": False, "output": req.aider_output}

    success, output = _run_aider_once(description, target_files)

    if not success and AIDER_MAX_RETRIES > 0:
        retry_instruction = f"The previous attempt failed. Please retry.\n\n{description}"
        success, retry_output = _run_aider_once(retry_instruction, target_files)
        output += f"\n\n--- RETRY ---\n{retry_output}"

    if not success:
        req.status = "failed"
        req.aider_output = output
        db.commit()
        return {"success": False, "output": output}

    try:
        github_client._git(["add", "-A"])
        github_client._git(["commit", "-m", f"copilot: {description[:72]}"])
        github_client.push_branch(branch)

        pr = github_client.create_pr(
            branch_name=branch,
            title=f"[Copilot] {description[:60]}",
            body=(
                f"## Copilot-Generated Change\n\n"
                f"**Request ID:** {request_id}\n\n"
                f"**Description:**\n{description}\n\n"
                f"**Files modified:** {', '.join(target_files)}\n\n"
                f"<details><summary>Aider output</summary>\n\n```\n{output[:3000]}\n```\n</details>"
            ),
        )
        req.pr_url = pr["html_url"]
        req.pr_number = pr["number"]
        req.status = "success"
        req.aider_output = output
        db.commit()
        return {"success": True, "pr_url": pr["html_url"], "output": output}

    except Exception as e:
        req.status = "failed"
        req.aider_output = output + f"\n\nPR creation failed: {e}"
        db.commit()
        return {"success": False, "output": req.aider_output}
