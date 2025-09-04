import httpx
from backend.config import MCP_BASE

def mcp_search(query: str, max_results: int = 5):
    """
    MCP-style HTTP client calling our tool server at /mcp/search.
    Returns a list of {title, href, snippet}.
    """
    try:
        url = f"{MCP_BASE}/mcp/search"
        r = httpx.get(url, params={"q": query, "max_results": max_results}, timeout=15.0)
        r.raise_for_status()
        data = r.json()
        return data.get("results", [])
    except Exception:
        return []