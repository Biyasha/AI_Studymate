
from backend import chunk_pdf_pages

# Sample PDF extraction output
sample_pages = [
    {
        "page_number": 1,
        "text": (
            "Operating systems manage computer hardware "
            "and software resources. They provide services "
            "for computer programs and users. "
        ) * 30
    },
    {
        "page_number": 2,
        "text": (
            "Process management is an important function "
            "of an operating system. It handles process "
            "creation, scheduling and termination. "
        ) * 30
    }
]

chunks = chunk_pdf_pages(sample_pages)

print("Total chunks:", len(chunks))

for chunk in chunks[:3]:
    print("\n--------------------------")
    print("Chunk ID:", chunk["chunk_id"])
    print("Page:", chunk["page_number"])
    print("Text:", chunk["text"])
