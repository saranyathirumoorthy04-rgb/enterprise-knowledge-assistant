import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

print("Connecting to Gemini...")

client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY"),
    http_options={"timeout": 60000}
)

print("Sending request...")

response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents="Explain RAG in two sentences.",
    config=types.GenerateContentConfig(
        max_output_tokens=150
    )
)

print("\nGemini response:")
print(response.text)

print("\nTest completed successfully!")