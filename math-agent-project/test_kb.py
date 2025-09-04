from backend.RAG.retriever import get_retriever, extract_answer_from_doc

retriever = get_retriever()
query = "Solve 2x+5=9"

docs = retriever.get_relevant_documents(query)
print("Retrieved docs:", len(docs))

for i, d in enumerate(docs, 1):
    print(f"\nDoc {i}:")
    print(d.page_content)
    print("Extracted answer:", extract_answer_from_doc(d.page_content))