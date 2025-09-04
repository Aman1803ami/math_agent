from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, END
from backend.RAG.retriever import get_retriever, extract_answer_from_doc,search_with_threshold
from backend.mcp_clients.search_clients import mcp_search
import asyncio
import sympy as sp

# --- State ---
class AgentState(TypedDict, total=False):
    question: str
    retrieved_docs: List[str]
    final_answer: str
    used: str
    search_snippets: List[dict]

retriever = get_retriever()

# --- Helpers ---
def try_sympy_solve(question: str) -> Optional[str]:
    """Try to solve simple equations with SymPy."""
    try:
        q = question.lower()
        if "solve" in q:
            expr = q.replace("solve for x:", "").replace("solve", "").strip()
            if "=" in expr:
                left, right = expr.split("=")
                expr = f"({left}) - ({right})"
            x = sp.symbols("x")
            sol = sp.solve(expr, x)
            if sol:
                return "Solution: " + ", ".join(str(s) for s in sol)
    except Exception:
        pass
    return None

# in n_retrieve_from_kb:
def n_retrieve_from_kb(state: AgentState):
    hits = search_with_threshold(state["question"], k=3, threshold=0.72)
    # store raw doc strings only if the hits list is non-empty
    docs = [h["doc"] for h in hits] if hits else []
    return {"retrieved_docs": docs}
def n_generate_from_kb(state: AgentState):
    docs = state.get("retrieved_docs", [])
    if not docs:
        return {}
    doc = docs[0]
    ans = extract_answer_from_doc(doc)
    if not ans:
        ans = doc
    return {"final_answer": ans, "used": "kb"}

def n_try_sympy(state: AgentState):
    ans = try_sympy_solve(state["question"])
    if ans:
        return {"final_answer": ans, "used": "sympy"}
    return {}

def n_web_search(state: AgentState):
    snippets = mcp_search(state["question"], max_results=5)
    if not snippets:
        return {"final_answer": "⚠ No useful web results found.", "used": "search"}
    lines = []
    for i, s in enumerate(snippets[:3], 1):
        lines.append(f"{i}. {s.get('title','')} — {s.get('snippet','')}")
    final = "Based on web results:\n" + "\n".join(lines) + "\n\n(Please verify manually.)"
    return {"final_answer": final, "used": "search", "search_snippets": snippets}

# --- Build graph ---
builder = StateGraph(AgentState)

builder.add_node("retrieve_from_kb", n_retrieve_from_kb)
builder.add_node("generate_from_kb", n_generate_from_kb)
builder.add_node("try_sympy", n_try_sympy)
builder.add_node("web_search", n_web_search)

builder.set_entry_point("retrieve_from_kb")

builder.add_conditional_edges("retrieve_from_kb",
    lambda s: "generate_from_kb" if s.get("retrieved_docs") else "try_sympy",
    {"generate_from_kb": "generate_from_kb", "try_sympy": "try_sympy"}
)

builder.add_conditional_edges("generate_from_kb",
    lambda s: END if s.get("final_answer") else "try_sympy",
    {END: END, "try_sympy": "try_sympy"}
)

builder.add_conditional_edges("try_sympy",
    lambda s: END if s.get("final_answer") else "web_search",
    {END: END, "web_search": "web_search"}
)

builder.add_edge("web_search", END)

app_graph = builder.compile()

# --- Public API ---
async def run_agent(question: str):
    try:
        print(f"[Agent] Received: {question}")
        state = await asyncio.to_thread(app_graph.invoke, {"question": question})
        print(f"[Agent] Final state: {state}")

        final_answer = state.get("final_answer", "").strip()
        used = state.get("used", "unknown")

        if not final_answer:
            final_answer = "❌ Sorry, I couldn't solve this problem."
            used = "fallback"

        return {
            "question": question,
            "final_answer": final_answer,
            "used": used,
            "search_snippets": state.get("search_snippets", [])
        }

    except Exception as e:
        print(f"[Agent] ERROR: {e}")
        return {
            "question": question,
            "final_answer": f"⚠ Internal error: {str(e)}",
            "used": "error",
            "search_snippets": []
        }