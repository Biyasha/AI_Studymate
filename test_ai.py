
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("API key not found in .env")

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(timeout=30000)
)

try:
    print("Connecting to Gemini...")

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents="Hello Gemini! Introduce yourself in one sentence."
    )

    print("\nGemini response:")
    print(response.text)

except Exception as e:
    print("\nError:", type(e).__name__, e)
