from backend import (
    initialize_database,
    save_quiz_attempt,
    save_flashcard_review,
    get_quiz_statistics,
    get_flashcard_statistics
)

# Initialize database
initialize_database()

# Test quiz tracking
save_quiz_attempt(
    document_name="Operating Systems.pdf",
    score=4,
    total_questions=5,
    difficulty="Medium"
)

# Test flashcard tracking
save_flashcard_review(
    document_name="Operating Systems.pdf",
    topic="Process Management",
    question="What is process scheduling?",
    review_status="Known"
)

# Display statistics
print("\nQUIZ STATISTICS")
print(get_quiz_statistics())

print("\nFLASHCARD STATISTICS")
print(get_flashcard_statistics())

print("\nDatabase test completed!")