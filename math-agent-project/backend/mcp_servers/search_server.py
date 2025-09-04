from fastapi import APIRouter, Query
from duckduckgo_search import DDGS

router = APIRouter()

@router.get("/search")
def mcp_search(q: str = Query(..., min_length=2), max_results: int = 5):
    """
    MCP-style tool endpoint (HTTP) that returns clean search results.
    """
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(q, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "href": r.get("href", ""),
                    "snippet": r.get("body", "")
                })
    except Exception:
        pass
    return {"query": q, "results": results}