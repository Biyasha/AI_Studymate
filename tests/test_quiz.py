
from backend import generate_quiz

sample_text = """
An operating system is system software that acts as an
interface between the user and computer hardware.

It manages memory, processes, files and input/output devices.

Operating systems provide services to application programs.
Process scheduling determines which process gets CPU time.
"""

quiz = generate_quiz(
    text=sample_text,
    num_questions=5,
    difficulty="Easy"
)

print("\nAI STUDYMATE QUIZ")

for index, question in enumerate(quiz["questions"], start=1):

    print(f"\nQuestion {index}: {question['question']}")

    for option_index, option in enumerate(question["options"], start=1):
        print(f"{option_index}. {option}")

    print("Correct answer:", question["correct_answer"])
    print("Explanation:", question["explanation"])

print("\nQuiz generation successful!")
