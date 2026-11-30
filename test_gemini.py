
print("Starting Gemini test...")

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

print("Loading Gemini...")

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0
)

print("Sending request to Gemini...")

response = llm.invoke("Explain RAG in two sentences.")

print("Gemini response:")
print(response.content)

print("Test completed!")