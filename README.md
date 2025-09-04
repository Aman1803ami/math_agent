📘 Math Agent — Retrieval-Augmented AI for Math

🚀 An intelligent math problem solver powered by FastAPI + LangGraph + SymPy + ChromaDB + MCP Search.
It combines RAG (Retrieval-Augmented Generation) with symbolic math solving (SymPy) and web search fallback — all inside a clean frontend UI.


---

✨ Features

📚 Knowledge Base (KB) — stores math Q&A in ChromaDB for fast retrieval

🧮 SymPy Solver — solves symbolic equations and returns step-by-step solutions

🌐 Web Search Fallback — uses DuckDuckGo via MCP, with math-snippet filtering

🧑‍🏫 Human Feedback Loop — users can mark answers as correct/incorrect

📥 Self-Learning KB — web/feedback answers get stored into KB for future reuse

🎨 Beautiful Frontend — dark theme, glowing buttons, interactive examples

⚡ FastAPI Backend — clean REST endpoints for solve, feedback, KB, and examples



---

🏗 Tech Stack

Backend: FastAPI, LangGraph, SymPy, ChromaDB, DuckDuckGo Search

Frontend: Pure HTML + CSS + JS (served from FastAPI /static)

Database: SQLite (for feedback) + ChromaDB (for KB)

Protocol: Model Context Protocol (MCP) for external search



---

📂 Project Structure

math-agent-project/
│── backend/
│   ├── agents/
│   │   └── langgraph_agent.py     # Agent workflow (KB → SymPy → Web)
│   ├── feedback/
│   │   ├── db.py                  # SQLite feedback DB
│   │   └── schema.py              # Pydantic model for feedback
│   ├── mcp_clients/
│   │   └── search_client.py       # DuckDuckGo MCP client
│   ├── rag/
│   │   ├── kb_loader.py           # Load JSONL dataset into Chroma
│   │   └── retriever.py           # Query KB
│   ├── static/
│   │   └── index.html             # Frontend UI
│   ├── guardrails/
│   │   └── input_guard.py         # Input validation (math-related only)
│   ├── main.py                    # FastAPI app entry
│   └── run_app.py                 # Start script
│── dataset/
│   └── math_dataset.jsonl         # Q&A dataset
│── README.md
│── requirements.txt


---

⚙ Installation

1️⃣ Clone repo

git clone https://github.com/yourusername/math-agent-project.git
cd math-agent-project

2️⃣ Setup backend

cd backend
python -m venv .venv
.venv\Scripts\activate     # (Windows)
source .venv/bin/activate  # (Mac/Linux)

pip install -r requirements.txt

3️⃣ Setup knowledge base

python rag/kb_loader.py

This ingests dataset/math_dataset.jsonl into ChromaDB.

4️⃣ Run backend

python run_app.py

Runs FastAPI on http://127.0.0.1:8000

5️⃣ Open frontend

Visit http://127.0.0.1:8000/static/index.html in browser.


---

🔑 API Endpoints

Endpoint	Method	Description

/solve	POST	Solve a math question
/feedback	POST	Submit feedback (correct/incorrect)
/feedback/all	GET	Fetch all feedback
/kb/examples	GET	Fetch random KB examples
/kb/recent	GET	Fetch recently added entries



---

🎨 Screenshots

Main Interface


Pipeline Flow



---

🚀 Future Improvements

🔍 Better step-by-step SymPy explanations

🤖 Optional LLM summarizer for web results

📈 Leaderboard benchmarking (JEE, MATH datasets)

☁ Deployment on HuggingFace Spaces



---

👨‍💻 Author

Made with ❤ by Aman Singh


---

👉 Would you like me to also add a diagram (architecture.png) and reference it in this README (so recruiters instantly see the flow)?
