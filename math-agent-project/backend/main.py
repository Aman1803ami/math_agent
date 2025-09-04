from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path

from backend.feedback.db import init_db, insert_feedback, fetch_all_feedback
from backend.feedback.schema import UserFeedback
from backend.guardrails.input_guard import is_math_related
from backend.RAG.kb_loader import ensure_kb
from backend.RAG.retriever import get_vectorstore
from backend.agents.langgraph_agent import run_agent
from backend.mcp_servers.search_server import router as mcp_router

app = FastAPI(title="Math Agent", version="1.0")

# Mount static (frontend)
STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Mount MCP-style tool server under /mcp
app.include_router(mcp_router, prefix="/mcp", tags=["mcp-tools"])

class SolveRequest(BaseModel):
    question: str

@app.on_event("startup")
def on_startup():
    init_db()
    ensure_kb()  # auto-ingest dataset into Chroma if empty

@app.get("/", response_class=HTMLResponse)
def serve_index():
    idx = STATIC_DIR / "index.html"
    return idx.read_text(encoding="utf-8")

@app.post("/solve")
async def solve(req: SolveRequest):
    q = req.question.strip()
    if not q:
        raise HTTPException(status_code=400, detail="Empty question")

    if not is_math_related(q):
        raise HTTPException(status_code=400, detail="Please ask a math-related question.")

    out = await run_agent(q)  # returns dict with final_answer, used, etc.
    if "error" in out:
        raise HTTPException(status_code=500, detail=f"Agent error: {out['error']}")
    return out

@app.post("/feedback")
def feedback(fb: UserFeedback):
    insert_feedback(fb.question, fb.system_answer, fb.is_correct, fb.corrected_solution)
    return {"status": "ok"}

@app.get("/feedback/all")
def get_feedback():
    return {"feedback": fetch_all_feedback()}

@app.get("/kb/recent")
def kb_recent(limit: int = 5):
    """
    Return the most recently added entries to KB.
    Useful for frontend sidebar 'Recently Learned'.
    """
    db = get_vectorstore()
    try:
        # Access underlying Chroma collection
        results = db._collection.peek(limit=limit)
        texts = results.get("documents", [])
        metas = results.get("metadatas", [])
        out = []
        for t, m in zip(texts, metas):
            out.append({"text": t, "source": m.get("source", "unknown")})
        return {"recent": out}
    except Exception as e:
        return {"recent": [], "error": str(e)}