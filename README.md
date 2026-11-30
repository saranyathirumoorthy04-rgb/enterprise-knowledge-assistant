
# Enterprise Knowledge Assistant (EKA)

An AI-powered Enterprise Knowledge Assistant that allows users to upload PDF documents and ask natural-language questions about their contents. Built using Retrieval-Augmented Generation (RAG), Google Gemini, LangChain, FAISS, FastAPI, and Streamlit.

## Project Overview

The Enterprise Knowledge Assistant helps users search and retrieve information from company documents using an AI-powered chatbot.

Instead of manually reading lengthy PDF files, users can upload documents, process them, and ask questions to receive context-based answers with source references.

## Features

- **PDF Upload:** Upload PDF documents through the Streamlit interface.
- **Multiple Document Support:** Add multiple PDFs to a shared knowledge base.
- **Document Processing:** Extract text and split it into manageable chunks.
- **Semantic Search:** Retrieve relevant information using Hugging Face embeddings and FAISS.
- **AI-Powered Answers:** Generate answers using Google Gemini.
- **Source References:** Display document names and page numbers.
- **Document Management:** List and delete uploaded documents.
- **Knowledge Base Rebuilding:** Rebuild the FAISS index after document deletion.
- **REST API:** Expose functionality through FastAPI.
- **Interactive Interface:** Use a Streamlit-based chatbot.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Frontend interface |
| FastAPI | REST API |
| Google Gemini | Language model |
| LangChain | RAG orchestration |
| Hugging Face | Text embeddings |
| FAISS | Vector database |
| PyPDF | PDF document processing |

## System Architecture

1. User uploads PDF documents through Streamlit.
2. Streamlit sends documents to the FastAPI backend.
3. FastAPI passes documents to the RAG pipeline.
4. PyPDFLoader extracts document text.
5. RecursiveCharacterTextSplitter divides text into chunks.
6. Hugging Face generates embeddings.
7. FAISS stores and searches document embeddings.
8. Relevant chunks are retrieved for user questions.
9. Google Gemini generates answers using the retrieved context.
10. Answers and source references are returned to Streamlit.

## Project Structure

```text
enterprise-knowledge-assistant/
│
├── app.py                  # Streamlit frontend
├── main.py                 # FastAPI backend
├── rag_pipeline.py         # RAG implementation
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── .gitignore              # Git ignore rules
├── Dockerfile              # Container configuration
│
├── data/
│   └── uploads/            # Uploaded PDF documents
│
├── vector_store/
│   └── faiss_index/        # FAISS vector database
│
└── tests/
    └── Test scripts
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd enterprise-knowledge-assistant
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure the Google API key

Create a `.env` file in the project root directory.

Add:

```env
GOOGLE_API_KEY=your_google_api_key
```

Replace the placeholder with your Google Gemini API key.

**Important:** Never upload your `.env` file or expose your API key publicly.

## Running the Application

The application uses two services.

### Terminal 1: Start FastAPI

```powershell
python -m uvicorn main:app --reload
```

API URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### Terminal 2: Start Streamlit

```powershell
streamlit run app.py
```

Open the application:

http://localhost:8501

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health check |
| POST | `/upload` | Upload a PDF |
| POST | `/process` | Process uploaded PDF |
| POST | `/ask` | Ask questions |
| GET | `/documents` | List uploaded documents |
| DELETE | `/documents/{filename}` | Delete a document |

## Example Question

**Question:**

How many annual leave days are provided?

**Example Answer:**

Full-time employees receive 24 days of paid annual leave per calendar year.

Answers depend on the contents of the uploaded documents.

## Future Enhancements

- User authentication and role-based access control.
- Persistent document metadata and management.
- Conversation history.
- Support for additional document formats.
- Improved answer evaluation and testing.
- Cloud deployment and production monitoring.

## Security Notes

- Keep API keys in environment variables.
- Do not commit confidential company documents.
- Do not expose private FAISS indexes or uploaded files publicly.
- Configure authentication and access controls before production use.

## Author

Developed as an Enterprise Knowledge Assistant project using Python, RAG, Google Gemini, FastAPI, and Streamlit.

---

**Project Status:** Working prototype with PDF ingestion, multi-document retrieval, question answering, source references, and document management.