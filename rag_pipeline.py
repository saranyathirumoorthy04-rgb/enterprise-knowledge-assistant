
import os
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment variables
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("Google API key not found. Check your .env file.")

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    google_api_key=GOOGLE_API_KEY,
    max_output_tokens=500
)

# Initialize Hugging Face embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

VECTOR_STORE_PATH = "vector_store/faiss_index"
def rebuild_vector_store(pdf_paths):

    all_chunks = []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    for pdf_path in pdf_paths:

        loader = PyPDFLoader(str(pdf_path))
        documents = loader.load()

        chunks = splitter.split_documents(documents)

        all_chunks.extend(chunks)

    if not all_chunks:
        if os.path.exists(VECTOR_STORE_PATH):
            import shutil
            shutil.rmtree(VECTOR_STORE_PATH)

        return 0

    vector_store = FAISS.from_documents(
        all_chunks,
        embeddings
    )

    vector_store.save_local(VECTOR_STORE_PATH)

    return len(all_chunks)



def process_pdf(pdf_path):

    # Load PDF
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    # Split documents into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No readable text found in the PDF.")

    # Create vector store directory
    os.makedirs(os.path.dirname(VECTOR_STORE_PATH), exist_ok=True)

    # Check whether FAISS database already exists
    if os.path.exists(os.path.join(VECTOR_STORE_PATH, "index.faiss")):

        # Load existing FAISS database
        vector_store = FAISS.load_local(
            VECTOR_STORE_PATH,
            embeddings,
            allow_dangerous_deserialization=True
        )

        # Add new PDF chunks to existing database
        vector_store.add_documents(chunks)

    else:

        # Create a new FAISS database
        vector_store = FAISS.from_documents(
            chunks,
            embeddings
        )

    # Save updated vector database
    vector_store.save_local(VECTOR_STORE_PATH)

    return len(chunks)



def ask_question(question):

    # Check whether vector database exists
    if not os.path.exists(VECTOR_STORE_PATH):
        return {
            "answer": "Please upload and process a PDF first.",
            "sources": []
        }

    # Load FAISS database
    vector_store = FAISS.load_local(
        VECTOR_STORE_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )

    # Retrieve relevant document chunks
    results = vector_store.similarity_search(
        question,
        k=3
    )

    if not results:
        return {
            "answer": "I couldn't find this information in the documents.",
            "sources": []
        }

    # Prepare context
    context = "\n\n".join(
        [doc.page_content for doc in results]
    )

    # Prepare prompt
    prompt = f"""
    You are an Enterprise Knowledge Assistant.

    Answer the question using ONLY the provided context.

    If the answer is not available in the context,
    say: I couldn't find this information in the provided documents.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """

    # Generate answer using Gemini
    response = llm.invoke(prompt)

    # Extract source information
    sources = [
        {
            "source": doc.metadata.get("source", "Unknown"),
            "page": doc.metadata.get("page", "Unknown")
        }
        for doc in results
    ]

    # Extract clean answer text
    answer = response.content

    if isinstance(answer, list):
        answer = "\n".join(
            item["text"]
            for item in answer
            if isinstance(item, dict) and item.get("type") == "text"
        )

    return {
        "answer": answer,
        "sources": sources
    }
