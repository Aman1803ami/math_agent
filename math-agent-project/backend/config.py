import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

# Chroma persistence
CHROMA_DIR = PROJECT_ROOT / "chroma_db"
CHROMA_DIR.mkdir(exist_ok=True, parents=True)

# Dataset path
DATASET_PATH = Path(r"c:\Users\Lenovo Idepad Gaming\Desktop\math-agent-project\knowledge_base\math_dataset.jsonl")

# Embedding model (free)
EMBED_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# MCP-style server base (we mount it inside same FastAPI app)
MCP_BASE = "http://127.0.0.1:8000"

# Feedback DB
FEEDBACK_DB = BASE_DIR / "feedback" / "feedback.db"
FEEDBACK_DB.parent.mkdir(exist_ok=True, parents=True)