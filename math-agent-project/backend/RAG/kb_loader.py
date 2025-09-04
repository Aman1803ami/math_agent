import json
from pathlib import Path
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from backend.config import DATASET_PATH, CHROMA_DIR, EMBED_MODEL_NAME

# Embedding model
_embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL_NAME)

# Persistent vectorstore
_vectorstore = Chroma(
    persist_directory=str(CHROMA_DIR),
    embedding_function=_embeddings
)

def ensure_kb():
    """
    Ensure the KB is populated at startup.
    If Chroma is empty, ingest the dataset.
    """
    try:
        count = _vectorstore._collection.count()  # type: ignore
    except Exception:
        count = 0

    if count and count > 0:
        print(f"[KB] Already contains {count} documents. Skipping ingestion.")
        return

    print("[KB] Ingesting dataset...")
    ingest_dataset(DATASET_PATH)
    print("[KB] Ingestion complete.")

def ingest_dataset(path: Path):
    """
    Load math Q&A pairs from a .json or .jsonl dataset
    and insert them into Chroma.
    """
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    texts, metadatas, ids = [], [], []

    if path.suffix == ".jsonl":
        # JSONL → one object per line
        with path.open("r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    print(f"[KB] Skipping invalid JSON line {i+1}")
                    continue

                q = obj.get("question", "").strip()
                a = obj.get("solution", "").strip()
                if not q or not a:
                    continue

                doc = f"Q: {q}\nA: {a}"
                texts.append(doc)
                metadatas.append({"source": "dataset"})
                ids.append(f"ds_{i}")
    else:
        # Normal JSON array
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Failed to parse {path}: {e}")

        for i, item in enumerate(data):
            q = item.get("question", "").strip()
            a = item.get("solution", "").strip()
            if not q or not a:
                continue

            doc = f"Q: {q}\nA: {a}"
            texts.append(doc)
            metadatas.append({"source": "dataset"})
            ids.append(f"ds_{i}")

    if texts:
        Chroma.from_texts(
            texts=texts,
            embedding=_embeddings,
            metadatas=metadatas,
            ids=ids,
            persist_directory=str(CHROMA_DIR)
        )
        print(f"[KB] Ingested {len(texts)} documents.")
    else:
        print("[KB] No valid documents found in dataset.")

def add_to_kb(question: str, solution: str, source: str = "web"):
    """
    Add a new Q&A pair into KB (continuous RAG).
    """
    doc = f"Q: {question}\nA: {solution}"
    Chroma.from_texts(
        texts=[doc],
        embedding=_embeddings,
        metadatas=[{"source": source}],
        ids=[f"web_{abs(hash(question))}"],
        persist_directory=str(CHROMA_DIR)
    )
    print(f"[KB] Added new doc from {source}: {question[:40]}...")