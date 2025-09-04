# backend/rag/retriever.py
from typing import List, Dict
from pathlib import Path
import math
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from backend.config import CHROMA_DIR, EMBED_MODEL_NAME

# Initialize embedding model and vectorstore singletons
_embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL_NAME)

# NOTE: using the same persist directory as your kb_loader
_vectorstore = Chroma(persist_directory=str(CHROMA_DIR), embedding_function=_embeddings)


def get_vectorstore() -> Chroma:
    """
    Return the Chroma vectorstore instance.
    """
    global _vectorstore
    return _vectorstore


def _convert_distance_to_similarity(distance: float) -> float:
    """
    Convert a distance score to a 0..1 similarity estimate.
    Chroma/FAISS may return different metrics; this is a simple heuristic:
      similarity = 1 / (1 + distance)
    That maps distance 0 -> 1, large distance -> 0.
    Tweak this function if you have a known score metric.
    """
    try:
        return 1.0 / (1.0 + float(distance))
    except Exception:
        return 0.0


def search_with_threshold(query: str, k: int = 3, threshold: float = 0.72) -> List[Dict]:
    """
    Perform a similarity search with score thresholding.

    Returns a list of dicts:
      [{"doc": <page_content>, "score": <raw_score>, "similarity": <0..1>}, ...]
    Only returns items whose similarity >= threshold.

    IMPORTANT:
      - threshold is a heuristic. Typical values: 0.65..0.82 depending on embedder.
      - If you set threshold too high you'll miss legitimate near-matches.
    """
    db = get_vectorstore()

    # Use similarity_search_with_score if available
    try:
        results = db.similarity_search_with_score(query, k=k)
        # results is a list of tuples: (Document, score)
    except Exception:
        # Fallback to similarity_search (no scores) — return raw docs (no thresholding)
        docs = db.similarity_search(query, k=k)
        return [{"doc": d.page_content, "score": None, "similarity": 1.0} for d in docs]

    filtered = []
    for doc, raw_score in results:
        # Many vectorstores return "distance" (lower is better). We convert to similarity.
        sim = _convert_distance_to_similarity(raw_score)
        if sim >= threshold:
            filtered.append({"doc": doc.page_content, "score": raw_score, "similarity": sim})
    return filtered
def get_retriever():
    return _vectorstore.as_retriever(search_kwargs={"k": 3})


def extract_answer_from_doc(doc: str) -> str:
    """
    Extract the 'A:' answer line from docs formatted as:
       Q: ...
       A: ...
    Fallback returns the full doc if no 'A:' found.
    """
    if not doc:
        return ""
    for line in doc.splitlines():
        if line.strip().lower().startswith("a:"):
            return line.split(":", 1)[1].strip()
    # try to heuristically detect lines starting with "Answer" or "Solution"
    for line in doc.splitlines():
        low = line.strip().lower()
        if low.startswith("answer") or low.startswith("solution"):
            # split on colon or dash or first numeric dot
            parts = line.split(":", 1)
            if len(parts) > 1:
                return parts[1].strip()
            return " ".join(parts).strip()
    return doc.strip()

 
