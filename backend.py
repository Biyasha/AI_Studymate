
import re
import time
import json
import sqlite3
from datetime import datetime
import hashlib

def chunk_pdf_pages(
    extracted_pages,
    chunk_size=800,
    chunk_overlap=120
):
    """
    Split extracted PDF pages into smaller text chunks.

    Each chunk retains its original PDF page number.
    """

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size."
        )

    chunks = []

    for page in extracted_pages:

        page_number = page["page_number"]
        text = page.get("text", "").strip()

        if not text:
            continue

        # Clean unnecessary whitespace
        text = re.sub(r"\s+", " ", text).strip()

        start = 0

        while start < len(text):

            end = min(start + chunk_size, len(text))

            # Prefer ending at a sentence or word boundary
            if end < len(text):
                boundary = max(
                    text.rfind(". ", start, end),
                    text.rfind("? ", start, end),
                    text.rfind("! ", start, end),
                    text.rfind(" ", start, end)
                )

                if boundary > start:
                    end = boundary + 1

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "chunk_id": f"page_{page_number}_chunk_{len(chunks) + 1}",
                    "text": chunk_text,
                    "page_number": page_number
                })

            if end >= len(text):
                break

            start = max(0, end - chunk_overlap)

    return chunks

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

_embedding_client = None


def get_embedding_client():
    global _embedding_client

    if _embedding_client is None:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing from your .env file."
            )

        _embedding_client = genai.Client(api_key=api_key)

    return _embedding_client


def generate_embeddings(chunks):
    """
    Generate Gemini embeddings for PDF text chunks.
    Preserve each chunk's ID and page number.
    """

    if not chunks:
        return []

    client = get_embedding_client()
    results = []

    for index, chunk in enumerate(chunks, start=1):

        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=chunk["text"],
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT",
                output_dimensionality=768
            )
        )

        vector = response.embeddings[0].values

        results.append({
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "page_number": chunk["page_number"],
            "embedding": list(vector)
        })

        print(
            f"Embedded chunk {index}/{len(chunks)}"
        )

    return results
 
import chromadb

# Persistent local ChromaDB storage
chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = chroma_client.get_or_create_collection(
    name="ai_studymate_documents",
    metadata={"hnsw:space": "cosine"}
)


def store_embeddings(embedded_chunks, document_name):
    """
    Store embedded PDF chunks in ChromaDB.
    """

    if not embedded_chunks:
        return 0

    # Unique document-specific IDs
    ids = [
        f"{document_name}_{chunk['chunk_id']}"
        for chunk in embedded_chunks
    ]

    documents = [
        chunk["text"]
        for chunk in embedded_chunks
    ]

    embeddings = [
        chunk["embedding"]
        for chunk in embedded_chunks
    ]

    metadatas = [
        {
            "document_name": document_name,
            "page_number": chunk["page_number"],
            "chunk_id": chunk["chunk_id"]
        }
        for chunk in embedded_chunks
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(ids)
def search_similar_chunks(question, document_name, n_results=3):
    if not question.strip():
        return []

    # Generate an embedding for the user's question
    client = get_embedding_client()

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=question,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=768
        )
    )

    query_embedding = list(response.embeddings[0].values)

    # Find the most relevant chunks in ChromaDB
    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where={"document_name": document_name},
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    if result["ids"] and result["ids"][0]:
        for i in range(len(result["ids"][0])):
            matches.append({
                "text": result["documents"][0][i],
                "page_number": result["metadatas"][0][i]["page_number"],
                "distance": result["distances"][0][i]
            })

    return matches


def generate_answer(question, document_name, n_results=4):
    """
    Generate an answer using relevant passages from the uploaded PDF.
    """

    # Retrieve relevant PDF chunks
    matches = search_similar_chunks(
        question,
        document_name,
        n_results=n_results
    )
    print("\n--- RAG RETRIEVAL DEBUG ---")

    for match in matches:
        print(
            f"Page: {match['page_number']} | "
            f"Distance: {match['distance']:.4f}"
        )

    print("---------------------------\n")

    if not matches:
        return {
            "answer": "Sorry, this is not in the uploaded notes.",
            "sources": []
        }

    # Prepare context with page references
    context = "\n\n".join(
        f"[PDF Page {match['page_number']}]\n{match['text']}"
        for match in matches
    )

    prompt = f"""
        You are AI StudyMate, a helpful learning companion.

        Answer the student's question using ONLY the information
        provided in the PDF context below.

        Instructions:
        1. Explain the answer clearly and simply.
        2. Do not invent facts that are not in the context.
        3. If the context does not contain the answer, say:
        "Sorry, this is not in the uploaded notes."
        4. Do not pretend that outside knowledge came from the PDF.

        PDF CONTEXT:
        {context}

        STUDENT QUESTION:
        {question}

        ANSWER:
        """

    # Generate the answer using Gemini
    client = get_embedding_client()

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )
            break

        except Exception as e:
            if "503" in str(e) and attempt < 2:
                time.sleep(2 ** (attempt + 1))
            else:
                raise

    answer = response.text or (
        "Sorry, I couldn't generate an answer."
    )
    sources = sorted({
        match["page_number"] for match in matches
    })

    return {
        "answer": answer,
        "sources": sources
    }


def generate_smart_summary(text, summary_type="Detailed", language="English"):
    """
    Generate an AI-powered structured summary from selected PDF text.
    """

    if not text or not text.strip():
        raise ValueError("No readable text provided for summarization.")

    client = get_embedding_client()

    prompt = f"""
You are AI StudyMate, an educational study assistant.

Analyze the following PDF content and create a useful study summary.

SUMMARY TYPE: {summary_type}
OUTPUT LANGUAGE: {language}

Requirements:
1. Overview: Explain the overall content clearly.
2. Key Concepts: Identify important concepts and explain each simply.
3. Chapter-wise: Organize the content into logical sections.
4. Important Points: List important facts useful for revision.
5. Use only information from the supplied document.
6. Do not invent chapter names or facts.
7. Write all content in {language}.

Return ONLY valid JSON in this exact structure:

{{
    "overview": "Summary text",
    "key_concepts": [
        {{
            "concept": "Concept name",
            "explanation": "Simple explanation"
        }}
    ],
    "chapter_wise": [
        {{
            "title": "Section title",
            "summary": "Section summary"
        }}
    ],
    "important_points": [
        "Important point 1",
        "Important point 2"
    ]
}}

PDF CONTENT:
{text}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.3
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty summary.")

    try:
        summary = json.loads(response.text)
    except json.JSONDecodeError as e:
        raise ValueError(
            "Gemini returned an invalid summary format."
        ) from e

    required_keys = [
        "overview",
        "key_concepts",
        "chapter_wise",
        "important_points"
    ]

    if not all(key in summary for key in required_keys):
        raise ValueError("The generated summary is missing required sections.")

    return summary


def generate_quiz(text, num_questions=5, difficulty="Medium"):
    """
    Generate MCQs using the uploaded PDF content.
    """

    if not text or not text.strip():
        raise ValueError("No readable document content provided.")

    if num_questions not in (5, 10, 15):
        raise ValueError("Choose 5, 10, or 15 questions.")

    if difficulty not in ("Easy", "Medium", "Hard"):
        raise ValueError("Invalid difficulty level.")

    client = get_embedding_client()

    prompt = f"""
You are AI StudyMate, an educational quiz generator.

Create exactly {num_questions} multiple-choice questions
using ONLY the supplied PDF content.

DIFFICULTY: {difficulty}

Requirements:
1. Each question must have exactly four options.
2. Only one option must be correct.
3. Include a clear explanation for the correct answer.
4. Avoid duplicate questions.
5. Do not invent information outside the document.
6. Make questions suitable for student revision.
7. Identify the main academic topic for every question.
8. Keep topic names short, clear, and consistent.
9. Use topics that are explicitly covered in the PDF.
Return ONLY valid JSON in this structure:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": [
                "Option A",
                "Option B",
                "Option C",
                "Option D"
            ],
            "correct_answer": "Option A",
            "explanation": "Explanation based on the PDF",
            "topic": "Main topic of this question"
        }}
    ]
}}

PDF CONTENT:
{text}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.3
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty quiz.")

    try:
        quiz = json.loads(response.text)
    except json.JSONDecodeError as e:
        raise ValueError("Gemini returned invalid quiz JSON.") from e

    questions = quiz.get("questions")

    if not isinstance(questions, list) or len(questions) != num_questions:
        raise ValueError("The generated quiz has an incorrect number of questions.")

    for question in questions:
        if (
            not isinstance(question.get("options"), list)
            or len(question["options"]) != 4
            or question.get("correct_answer") not in question["options"]
            or not question.get("question")
            or not question.get("explanation")or not question.get("explanation")
            or not question.get("topic")
        ):
            raise ValueError("The generated quiz contains an invalid question.")

    return quiz
def generate_flashcards(text, num_cards=10):
    """
    Generate AI-powered flashcards from document text.
    """

    if not text or not text.strip():
        raise ValueError("Document text cannot be empty.")

    if num_cards not in [5, 10, 15]:
        raise ValueError("Number of flashcards must be 5, 10, or 15.")

    client = get_embedding_client()

    prompt = f"""
    You are an educational flashcard generator.

    Create exactly {num_cards} useful flashcards based ONLY
    on the document content below.

    Each flashcard must contain:
    - question: A clear question or concept on the front.
    - answer: A short, accurate explanation on the back.
    - topic: The related topic or subject.

    Make the questions useful for revision and understanding.
    Avoid duplicate questions.

    Return valid JSON in this exact format:
    {{
        "flashcards": [
            {{
                "question": "What is an operating system?",
                "answer": "An operating system is system software that manages computer hardware and software resources.",
                "topic": "Operating Systems"
            }}
        ]
    }}

    Document Content:
    {text[:25000]}
    """

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={
                    "response_mime_type": "application/json"
                }
            )
            break

        except Exception as e:
            if "503" in str(e) or "UNAVAILABLE" in str(e):
                if attempt == 2:
                    raise
                time.sleep(2 ** (attempt + 1))
            else:
                raise

    result = json.loads(response.text)

    flashcards = result.get("flashcards", [])

    if len(flashcards) != num_cards:
        raise ValueError(
            f"Expected {num_cards} flashcards, "
            f"but received {len(flashcards)}."
        )

    for card in flashcards:
        if not all(
            card.get(field)
            for field in ["question", "answer", "topic"]
        ):
            raise ValueError("A flashcard is missing required information.")

    return result 
# ==========================================
# SQLITE LEARNING PROGRESS TRACKING
# ==========================================

DATABASE_NAME = "studymate_progress.db"


def get_db_connection():
    """Create a connection to the SQLite database."""

    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create learning progress tables if they don't exist."""

    connection = get_db_connection()
    cursor = connection.cursor()

    # Quiz attempts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_name TEXT NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            percentage REAL NOT NULL,
            difficulty TEXT,
            created_at TEXT NOT NULL
        )
    """)

    # Flashcard review activity table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS flashcard_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_name TEXT NOT NULL,
            topic TEXT,
            question TEXT NOT NULL,
            review_status TEXT NOT NULL,
            reviewed_at TEXT NOT NULL
        )
    """)

    # Weak topic tracking table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS weak_topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_name TEXT NOT NULL,
            topic TEXT NOT NULL,
            incorrect_count INTEGER DEFAULT 1,
            correct_count INTEGER DEFAULT 0,
            last_attempted TEXT NOT NULL,
            UNIQUE(document_name, topic)
        )
    """)

    connection.commit()
    connection.close()

def save_topic_performance(document_name, topic, is_correct):
    """Save and update student performance for each quiz topic."""

    if not document_name or not topic:
        return

    connection = get_db_connection()
    cursor = connection.cursor()

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if is_correct:
        cursor.execute("""
            INSERT INTO weak_topics (
                document_name,
                topic,
                incorrect_count,
                correct_count,
                last_attempted
            )
            VALUES (?, ?, 0, 1, ?)

            ON CONFLICT(document_name, topic)
            DO UPDATE SET
                correct_count = correct_count + 1,
                last_attempted = excluded.last_attempted
        """, (document_name, topic, current_time))

    else:
        cursor.execute("""
            INSERT INTO weak_topics (
                document_name,
                topic,
                incorrect_count,
                correct_count,
                last_attempted
            )
            VALUES (?, ?, 1, 0, ?)

            ON CONFLICT(document_name, topic)
            DO UPDATE SET
                incorrect_count = incorrect_count + 1,
                last_attempted = excluded.last_attempted
        """, (document_name, topic, current_time))

    connection.commit()
    connection.close()

def get_weak_topics(document_name):
    """Retrieve weak topics for a document."""

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            topic,
            incorrect_count,
            correct_count,
            last_attempted
        FROM weak_topics
        WHERE document_name = ?
        ORDER BY incorrect_count DESC
    """, (document_name,))

    results = cursor.fetchall()
    connection.close()

    return results

def save_quiz_attempt(
    document_name,
    score,
    total_questions,
    difficulty
):
    """Save a completed quiz attempt."""

    if total_questions <= 0:
        raise ValueError("Total questions must be greater than zero.")

    percentage = (score / total_questions) * 100
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO quiz_attempts (
            document_name,
            score,
            total_questions,
            percentage,
            difficulty,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        document_name,
        score,
        total_questions,
        percentage,
        difficulty,
        created_at
    ))

    connection.commit()
    connection.close()


def save_flashcard_review(
    document_name,
    topic,
    question,
    review_status
):
    """Save a flashcard review."""

    if review_status not in ("Known", "Needs Revision"):
        raise ValueError("Invalid flashcard review status.")

    reviewed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO flashcard_reviews (
            document_name,
            topic,
            question,
            review_status,
            reviewed_at
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        document_name,
        topic,
        question,
        review_status,
        reviewed_at
    ))

    connection.commit()
    connection.close()


def get_quiz_statistics():
    """Retrieve quiz performance statistics."""

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_attempts,
            AVG(percentage) AS average_score,
            MAX(percentage) AS best_score
        FROM quiz_attempts
    """)

    result = dict(cursor.fetchone())
    connection.close()

    return result


def get_flashcard_statistics():
    """Retrieve flashcard review statistics."""

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_reviews,
            SUM(
                CASE WHEN review_status = 'Known'
                THEN 1 ELSE 0 END
            ) AS known_cards,
            SUM(
                CASE WHEN review_status = 'Needs Revision'
                THEN 1 ELSE 0 END
            ) AS revision_cards
        FROM flashcard_reviews
    """)

    result = dict(cursor.fetchone())
    connection.close()

    return result
def get_recent_quiz_attempts(limit=5, document_name=None):
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row

    if document_name:
        rows = conn.execute(
            """
            SELECT document_name, score, total_questions,
                   percentage, difficulty, created_at
            FROM quiz_attempts
            WHERE document_name = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (document_name, limit)
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT document_name, score, total_questions,
                   percentage, difficulty, created_at
            FROM quiz_attempts
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    conn.close()
    return [dict(row) for row in rows]

def get_recent_flashcard_reviews(limit=5, document_name=None):
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row

    if document_name:
        rows = conn.execute(
            """
            SELECT document_name, topic, question,
                   review_status, reviewed_at
            FROM flashcard_reviews
            WHERE document_name = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (document_name, limit)
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT document_name, topic, question,
                   review_status, reviewed_at
            FROM flashcard_reviews
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    conn.close()
    return [dict(row) for row in rows]
def get_topics_covered():
    conn = get_db_connection()

    result = conn.execute(
        """
        SELECT COUNT(DISTINCT topic)
        FROM flashcard_reviews
        WHERE topic IS NOT NULL AND topic != ''
        """
    ).fetchone()

    conn.close()

    return result[0] or 0
def save_document_record(
    document_name,
    page_count,
    uploaded_at,
    document_bytes,
    extracted_pages
):
    # Generate a unique fingerprint for the PDF content
    content_hash = hashlib.sha256(document_bytes).hexdigest()

    conn = get_db_connection()

    # Create the table if it doesn't exist
    conn.execute("""
        CREATE TABLE IF NOT EXISTS document_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_name TEXT NOT NULL,
            page_count INTEGER,
            uploaded_at TEXT,
            processed_at TEXT,
            content_hash TEXT
        )
    """)

    # Add the hash column to older databases if necessary
    columns = [
        row[1]
        for row in conn.execute(
            "PRAGMA table_info(document_history)"
        ).fetchall()
    ]

    if "content_hash" not in columns:
        conn.execute(
            "ALTER TABLE document_history ADD COLUMN content_hash TEXT"
        )
    columns = [
        row[1]
        for row in conn.execute(
            "PRAGMA table_info(document_history)"
        ).fetchall()
    ]

    if "extracted_pages" not in columns:
        conn.execute(
            "ALTER TABLE document_history "
            "ADD COLUMN extracted_pages TEXT"
        )
    # Ensure each PDF content hash is unique
    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        idx_document_content_hash
        ON document_history(content_hash)
    """)

    # Insert new PDF or update its existing record
    conn.execute("""
        INSERT INTO document_history (
            document_name,
            page_count,
            uploaded_at,
            processed_at,
            content_hash,
            extracted_pages
        )
        VALUES (?, ?, ?, ?, ?, ?)

        ON CONFLICT(content_hash) DO UPDATE SET
            document_name = excluded.document_name,
            page_count = excluded.page_count,
            uploaded_at = excluded.uploaded_at,
            processed_at = excluded.processed_at,
            extracted_pages = excluded.extracted_pages
    """, (
        document_name,
        page_count,
        uploaded_at,
        datetime.now().strftime("%d %b %Y, %I:%M %p"),
        content_hash,
        json.dumps(extracted_pages)
    ))
    conn.commit()
    conn.close()

def get_recent_documents(limit=5):
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row

    rows = conn.execute(
        """
        SELECT document_name, page_count, uploaded_at, processed_at
        FROM document_history
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,)
    ).fetchall()

    conn.close()

    return [dict(row) for row in rows]

def get_document_content(document_name):
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row

    row = conn.execute(
        """
        SELECT extracted_pages
        FROM document_history
        WHERE document_name = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (document_name,)
    ).fetchone()

    conn.close()

    if row is None or not row["extracted_pages"]:
        return None

    return json.loads(row["extracted_pages"])

def get_document_count():
    conn = get_db_connection()

    result = conn.execute(
        """
        SELECT COUNT(DISTINCT document_name)
        FROM document_history
        """
    ).fetchone()

    conn.close()

    return result[0] or 0

def get_document_quiz_statistics(document_name):
    conn = get_db_connection()

    result = conn.execute(
        """
        SELECT
            COUNT(*) AS total_attempts,
            AVG(percentage) AS average_score,
            MAX(percentage) AS best_score
        FROM quiz_attempts
        WHERE document_name = ?
        """,
        (document_name,)
    ).fetchone()

    conn.close()

    return {
        "total_attempts": result[0] or 0,
        "average_score": result[1],
        "best_score": result[2]
    }

def get_document_flashcard_statistics(document_name):
    conn = get_db_connection()

    result = conn.execute(
        """
        SELECT
            COUNT(*) AS total_reviews,
            SUM(CASE WHEN review_status = 'Known'
                THEN 1 ELSE 0 END) AS known_cards,
            SUM(CASE WHEN review_status = 'Needs Revision'
                THEN 1 ELSE 0 END) AS revision_cards
        FROM flashcard_reviews
        WHERE document_name = ?
        """,
        (document_name,)
    ).fetchone()

    conn.close()

    return {
        "total_reviews": result[0] or 0,
        "known_cards": result[1] or 0,
        "revision_cards": result[2] or 0
    }