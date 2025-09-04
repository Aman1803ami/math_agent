import sqlite3
from backend.config import FEEDBACK_DB
from backend.RAG.kb_loader import add_to_kb

def init_db():
    conn = sqlite3.connect(FEEDBACK_DB)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT,
        system_answer TEXT,
        is_correct INTEGER,
        corrected_solution TEXT
    )
    """)
    conn.commit()
    conn.close()

def insert_feedback(question: str, system_answer: str, is_correct: bool, corrected_solution: str | None):
    conn = sqlite3.connect(FEEDBACK_DB)
    c = conn.cursor()
    c.execute(
        "INSERT INTO feedback (question, system_answer, is_correct, corrected_solution) VALUES (?, ?, ?, ?)",
        (question, system_answer, int(is_correct), corrected_solution)
    )
    conn.commit()
    conn.close()

    # Continuous RAG: store to KB only if marked correct
    if is_correct:
        add_to_kb(question, system_answer, source="web")

def fetch_all_feedback():
    conn = sqlite3.connect(FEEDBACK_DB)
    c = conn.cursor()
    c.execute("SELECT id, question, system_answer, is_correct, corrected_solution FROM feedback ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return [
        {
            "id": r[0],
            "question": r[1],
            "system_answer": r[2],
            "is_correct": bool(r[3]),
            "corrected_solution": r[4]
        } for r in rows
    ]