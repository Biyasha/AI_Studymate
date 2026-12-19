# AI StudyMate

**Document Q&A + Learning Companion**

AI StudyMate is a proposed Generative AI learning application that helps students learn from their own PDF study materials, ask source-backed questions, revise concepts, practise with quizzes and flashcards, and track topics that need further practice.

## Planned modules

1. PDF document processing
2. Source-backed document Q&A
3. Explanations and summaries
4. Quizzes and flashcards
5. Learning progress tracking
6. Grounded responses

## Proposed technology stack

| Technology | Planned role |
|---|---|
| Python | Main application language |
| Streamlit | Student interface |
| PyMuPDF | PDF text and page extraction |
| Sentence Transformers | Text embeddings |
| ChromaDB | Vector storage and retrieval |
| LLM API | Answer and learning-content generation |
| SQLite | Quiz and progress data |
| Git / GitHub | Version control and project hosting |

The LLM provider and exact embedding model are still to be evaluated. These are proposed choices for the first review, not final implementation claims.

## Repository structure

```text
AI-StudyMate/
├── docs/
│   ├── AI_StudyMate_Planning_Report.docx
│   └── architecture-diagram.png
├── .env.example
├── .gitignore
└── README.md
```

Implementation folders will be added after the first mentor review.

## Security

- Never commit `.env` or real API keys.
- Keep credentials in your local environment.
- `.env.example` contains placeholders only.
- Do not upload private or sensitive study documents.

## Current status

Planning stage. No application code has been implemented in this repository yet.
