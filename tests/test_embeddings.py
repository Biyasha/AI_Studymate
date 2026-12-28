
from backend import chunk_pdf_pages, generate_embeddings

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

# Step 1: Chunk the PDF text
chunks = chunk_pdf_pages(sample_pages)

# Step 2: Generate embeddings
embedded_chunks = generate_embeddings(chunks)

print("\nTotal chunks:", len(embedded_chunks))

if embedded_chunks:

    first = embedded_chunks[0]

    print("\nFirst chunk ID:", first["chunk_id"])
    print("PDF page:", first["page_number"])
    print("Vector dimensions:", len(first["embedding"]))
    print("First 5 vector values:", first["embedding"][:5])

    print("\nEmbedding generation successful!")

