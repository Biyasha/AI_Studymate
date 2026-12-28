
from backend import (
    chunk_pdf_pages,
    generate_embeddings,
    store_embeddings,
    collection
)

# Sample PDF pages
sample_pages = [
    {
        "page_number": 1,
        "text": (
            "Operating systems manage hardware and software. "
            "They manage memory, processes and files. "
        ) * 20
    },
    {
        "page_number": 2,
        "text": (
            "Process scheduling determines which process "
            "gets CPU time. It helps manage execution. "
        ) * 20
    }
]

document_name = "OS_Test_Document"

# 1. Chunk
chunks = chunk_pdf_pages(sample_pages)
print("Chunks created:", len(chunks))

# 2. Generate embeddings
embedded_chunks = generate_embeddings(chunks)
print("Embeddings generated:", len(embedded_chunks))

# 3. Store in ChromaDB
stored = store_embeddings(
    embedded_chunks,
    document_name
)

print("Chunks stored:", stored)

# 4. Verify storage
result = collection.get(
    where={"document_name": document_name},
    include=["documents", "metadatas"]
)

print("Database records:", len(result["ids"]))

if result["ids"]:
    print("First stored page:", result["metadatas"][0]["page_number"])
    print("First stored text:", result["documents"][0][:150])

    print("\nChromaDB storage successful!")
