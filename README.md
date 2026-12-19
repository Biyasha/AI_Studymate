# AI StudyMate

AI StudyMate is a document-based learning companion. Students can upload study PDFs, ask questions grounded in their content, use revision tools, and track quiz progress.

## Planned stack
- Python and Streamlit
- PyMuPDF for PDF extraction
- Sentence Transformers for embeddings
- ChromaDB for semantic search
- LLM API for selected language-generation tasks
- SQLite for learning progress

AI is not used for every operation. PDF handling, extraction, chunking, metadata, storage and progress calculations use regular application logic. The LLM is used for selected language tasks, with answers grounded in retrieved document content.

## Security
Keep real API keys in a local `.env` file. Never commit `.env` or real keys. Use `.env.example` with placeholder values.
