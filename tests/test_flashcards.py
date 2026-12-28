from backend import generate_flashcards

sample_text = """
An operating system is system software that manages computer hardware
and software resources.

Process management is an important function of an operating system.
It handles process creation, scheduling, and termination.

Memory management controls the allocation and deallocation of memory
to different processes.
"""

try:
    result = generate_flashcards(
        text=sample_text,
        num_cards=5
    )

    print("\nAI FLASHCARDS\n")

    for index, card in enumerate(result["flashcards"], start=1):
        print(f"Flashcard {index}")
        print("Question:", card["question"])
        print("Answer:", card["answer"])
        print("Topic:", card["topic"])
        print("-" * 50)

except Exception as e:
    print("Error:", e)