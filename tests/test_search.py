from backend import search_similar_chunks

question = "What is process scheduling?"
document_name = "OS_Test_Document"

results = search_similar_chunks(
    question,
    document_name,
    n_results=3
)

print("\nSearch Results:")

for index, result in enumerate(results, start=1):
    print(f"\nResult {index}")
    print("Page:", result["page_number"])
    print("Distance:", result["distance"])
    print("Text:", result["text"][:300])