"""
Nightly job: queries arXiv + Semantic Scholar, dedupes, scores relevance via Gemini,
sets scoop alerts for papers overlapping our 3 contributions.
"""
import httpx
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.models import Paper
from backend.gemini import call_gemini_json
from backend.context_selector import get_project_brief
from backend.config import keywords as kw_config


ARXIV_API = "https://export.arxiv.org/api/query"
SEMANTIC_SCHOLAR_API = "https://api.semanticscholar.org/graph/v1/paper/search"

CONTRIBUTIONS = """
1. Optimal-assignment (Hungarian) feature matching outperforms greedy cosine-similarity baseline for cross-model SAE features.
2. SAE training hyperparameters (L1 penalty, dictionary size, training steps) affect measured universality.
3. Feature universality varies with model scale using Pythia and Gemma Scope pretrained SAEs.
"""


def _arxiv_search(query: str, max_results: int = 10) -> list[dict]:
    params = {
        "search_query": f'ti:"{query}" OR abs:"{query}"',
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    try:
        with httpx.Client(timeout=60.0, follow_redirects=True) as client:
            resp = client.get(ARXIV_API, params=params)
            resp.raise_for_status()

        ns = {"atom": "http://www.w3.org/2005/Atom"}
        root = ET.fromstring(resp.text)
        papers = []
        for entry in root.findall("atom:entry", ns):
            arxiv_id = entry.find("atom:id", ns).text.split("/abs/")[-1].split("v")[0]
            papers.append({
                "arxiv_id": arxiv_id,
                "title": entry.find("atom:title", ns).text.strip().replace("\n", " "),
                "abstract": entry.find("atom:summary", ns).text.strip(),
                "authors": ", ".join(
                    a.find("atom:name", ns).text
                    for a in entry.findall("atom:author", ns)
                ),
                "url": f"https://arxiv.org/abs/{arxiv_id}",
                "published_date": entry.find("atom:published", ns).text[:10],
                "source": "arxiv",
            })
        return papers
    except httpx.ReadTimeout:
        print(f"[paper_scout] arXiv timeout for query: {query!r}")
        return []


def _semantic_scholar_search(query: str, limit: int = 5) -> list[dict]:
    with httpx.Client(timeout=30, follow_redirects=True) as client:
        resp = client.get(
            SEMANTIC_SCHOLAR_API,
            params={
                "query": query,
                "limit": limit,
                "fields": "paperId,title,abstract,authors,year,externalIds,url",
            },
        )
        if resp.status_code != 200:
            return []
        data = resp.json()

    papers = []
    for p in data.get("data", []):
        arxiv_id = p.get("externalIds", {}).get("ArXiv", p["paperId"])
        papers.append({
            "arxiv_id": f"ss_{arxiv_id}",
            "title": p.get("title", ""),
            "abstract": p.get("abstract", ""),
            "authors": ", ".join(a.get("name", "") for a in p.get("authors", [])),
            "url": p.get("url", f"https://www.semanticscholar.org/paper/{p['paperId']}"),
            "published_date": str(p.get("year", "unknown")),
            "source": "semantic_scholar",
        })
    return papers


def _score_and_summarise(paper: dict, brief: str, db: Session) -> dict:
    prompt = f"""You are a research assistant. You MUST respond with valid JSON only — no explanation, no markdown, no extra text before or after.

Task:
1. Write a 3-sentence summary of the paper focused on what is novel.
2. Score relevance from 0.0 to 1.0 against the project brief (1.0 = directly relevant).
3. If relevance > 0.7, check if this paper overlaps any of our 3 claimed contributions and write a one-line scoop_reason (empty string if no overlap).

Your entire response must be this JSON object and nothing else:
{{"summary": "...", "relevance_score": 0.85, "scoop_alert": false, "scoop_reason": ""}}

PROJECT BRIEF (excerpt):
{brief[:1500]}

OUR 3 CONTRIBUTIONS:
{CONTRIBUTIONS}

PAPER TITLE: {paper['title']}

PAPER ABSTRACT: {paper['abstract'][:1000]}
"""
    result = call_gemini_json(prompt, task="paper_scout", db=db)
    return result


def run_paper_scout(db: Session) -> dict:
    brief = get_project_brief()
    arxiv_keywords = kw_config.get("arxiv", [])
    ss_keywords = kw_config.get("semantic_scholar", [])

    raw_papers: list[dict] = []
    for kw in arxiv_keywords[:4]:
        raw_papers.extend(_arxiv_search(kw, max_results=2))
    for kw in ss_keywords[:3]:
        raw_papers.extend(_semantic_scholar_search(kw, limit=3))

    # Dedupe by arxiv_id
    seen_ids = {r.arxiv_id for r in db.query(Paper.arxiv_id).all()}
    new_papers = []
    seen_this_run = set()
    for p in raw_papers:
        if p["arxiv_id"] not in seen_ids and p["arxiv_id"] not in seen_this_run:
            seen_this_run.add(p["arxiv_id"])
            new_papers.append(p)

    added = 0
    scoop_count = 0
    batch = [p for p in new_papers if p.get("abstract")][:10]
    for i, p in enumerate(batch):
        if i > 0:
            time.sleep(15)
        try:
            scored = _score_and_summarise(p, brief, db)
        except Exception as e:
            print(f"[paper_scout] scoring failed for {p['arxiv_id']}: {type(e).__name__}: {e}")
            scored = {"summary": "", "relevance_score": 0.0, "scoop_alert": False, "scoop_reason": ""}

        paper = Paper(
            arxiv_id=p["arxiv_id"],
            title=p["title"],
            authors=p["authors"],
            abstract=p["abstract"],
            url=p["url"],
            published_date=p["published_date"],
            source=p["source"],
            summary=scored.get("summary", ""),
            relevance_score=float(scored.get("relevance_score") or 0.0),
            scoop_alert=scored.get("scoop_alert", False),
            scoop_reason=scored.get("scoop_reason", ""),
        )
        db.add(paper)
        added += 1
        if paper.scoop_alert:
            scoop_count += 1

    db.commit()
    return {"papers_added": added, "scoop_alerts": scoop_count}
