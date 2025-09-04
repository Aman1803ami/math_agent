# Final Proposal – Math Routing Agent

## 1. Guardrails
- *Input Guardrail:* Ensures only math-related queries are processed. Implemented with keyword/regex matching.
- *Output Guardrail:* Filters low-quality outputs (“I don’t know”, “sorry”) before sending to user.

## 2. Knowledge Base
- Dataset: math_dataset.jsonl (sample algebra, calculus, probability, geometry problems).
- Storage: *ChromaDB* with Sentence-Transformers embeddings.
- Example query: “Solve the quadratic equation x^2 - 5x + 6 = 0.” → retrieved solution from KB.

## 3. Web Search / MCP Setup
- *MCP Search Server* wraps Tavily API as a FastAPI service.
- *MCP Client* fetches web results when KB misses.
- Example: “Who discovered calculus?” → Fallback search via MCP.

## 4. LangGraph Workflow
- Graph State: {question, retrieved_context, search_context, final_answer, requires_feedback}
- Nodes: retrieve_from_kb → (generate_from_kb | web_search → generate_from_search) → evaluate_response
- Conditional routing based on KB hit.

## 5. Human-in-the-loop
- Feedback schema: {question, system_answer, is_correct, corrected_solution}
- SQLite database for storage.
- DSPy BootstrapFewShot optimizer applied to improve future answers.

## 6. Frontend
- React app with:
  - Question input field
  - Display of step-by-step solution
  - Feedback form (Yes/No, correction text area)

## 7. Testing
- Example KB and non-KB questions tested.
- (Optional) JEE Bench evaluation: Accuracy measured across algebra subset.

## Deliverables
- *Source code*: /backend, /frontend, /knowledge_base
- *PDF (this doc)*: docs/Final_Proposal.pdf
- *Demo video*: Walkthrough of architecture + live demo.