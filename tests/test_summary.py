from backend import generate_smart_summary

sample_text = """
An operating system is system software that acts as an
interface between the user and computer hardware.

It manages computer resources such as memory, processes,
files and input/output devices.

Operating systems provide services to application programs
and help users interact with the computer.
"""

result = generate_smart_summary(
    text=sample_text,
    summary_type="Detailed",
    language="English"
)

print("\nOVERVIEW:")
print(result["overview"])

print("\nKEY CONCEPTS:")
for concept in result["key_concepts"]:
    print(concept["concept"])
    print(concept["explanation"])

print("\nCHAPTER-WISE:")
for section in result["chapter_wise"]:
    print(section["title"])
    print(section["summary"])

print("\nIMPORTANT POINTS:")
for point in result["important_points"]:
    print("-", point)