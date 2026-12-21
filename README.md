# 📚 AI StudyMate

**Document Q&A + Learning Companion**

AI StudyMate is a Generative AI-powered learning application designed to help students learn from their own PDF study materials. It aims to support source-backed question answering, concept explanations, summaries, quizzes, flashcards, and learning progress tracking.

## 🚀 Project Overview

Students can upload their study PDFs and use AI-powered features to understand and revise their learning materials.

The project is being developed incrementally, starting with PDF processing and AI integration.

## ✨ Planned Features

1. PDF document upload and text extraction
2. Source-backed document Q&A
3. AI-powered explanations and summaries
4. Automatic quiz generation
5. Flashcard generation
6. Learning progress tracking
7. Grounded responses based on uploaded documents

## 🛠️ Technology Stack

| Technology | Purpose | Status |
|---|---|---|
| Python | Main application language | Implemented |
| Streamlit | User interface | Implemented |
| PyMuPDF | PDF text and page extraction | Implemented |
| Gemini API | AI response generation | API connection tested |
| Sentence Transformers | Text embeddings | Planned |
| ChromaDB | Vector storage and retrieval | Planned |
| SQLite | Quiz and progress data | Planned |
| Git / GitHub | Version control and project hosting | In use |

*The embedding model and complete RAG architecture will be finalized during further development.*

## 📁 Repository Structure

```text
AI-StudyMate/
│
├── docs/
│   ├── AI_StudyMate_Planning_Report.pdf
│   └── AI_StudyMate_Architecture.png
│
├── app.py                  # Streamlit PDF upload and text extraction
├── test_ai.py              # Gemini API connection test
├── test_pdf.py             # PyMuPDF installation test
│
├── .env.example            # Environment variable template
├── .gitignore              # Git ignored files configuration
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

*The `.env` file and virtual environment are maintained locally and excluded from version control.*

## ⚙️ Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Biyasha/AI_Studymate.git
cd AI_Studymate
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file and add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload the actual `.env` file.

### 5. Run the application

```bash
streamlit run app.py
```

## 🔐 Security

- Never commit `.env` or real API keys.
- Keep API credentials in local environment variables.
- `.env.example` contains placeholders only.
- Do not upload private or sensitive study documents.
- The virtual environment is excluded from Git.

## 📌 Current Development Status

**Stage 2 – Initial Implementation**

Completed:
- Project setup and virtual environment configuration.
- `.env`, `.env.example`, and `.gitignore` setup.
- Gemini API connection tested successfully.
- Basic Streamlit application created.
- PDF upload functionality implemented.
- PDF text extraction using PyMuPDF.
- Page-wise text extraction with page numbers.

Upcoming:
- Improve PDF processing and error handling.
- Implement document chunking and embeddings.
- Integrate ChromaDB for vector storage.
- Develop source-backed document Q&A using RAG.
- Add AI-powered summaries, quizzes, and flashcards.
- Implement learning progress tracking using SQLite.

## 🎯 Project Goal

To build an intelligent learning companion that helps students understand, revise, and practise using their own study materials.
