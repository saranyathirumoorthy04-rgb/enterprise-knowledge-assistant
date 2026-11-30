
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pathlib import Path
import uuid
from datetime import datetime

from rag_pipeline import process_pdf, ask_question, rebuild_vector_store

app = FastAPI(
    title="Enterprise Knowledge Assistant API",
    description="Gemini-powered PDF chatbot API",
    version="1.0.0"
)

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Store uploaded document information
documents = []

# Load existing PDFs when the server starts
for file_path in UPLOAD_DIR.glob("*.pdf"):
    documents.append({
        "id": file_path.name,
        "filename": file_path.name,
        "path": str(file_path),
        "uploaded_at": datetime.fromtimestamp(
            file_path.stat().st_mtime
        ).strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Processed"
    })

# Store the most recently uploaded PDF
uploaded_pdf_path = None

# Track whether the PDF has been processed
pdf_processed = False

class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "Enterprise Knowledge Assistant API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# LIST DOCUMENTS
@app.get("/documents")
def list_documents():

    document_list = []

    for doc in documents:

        file_path = Path(doc["path"])

        if file_path.exists():

            document_list.append({
                "id": doc["id"],
                "filename": doc["filename"],
                "size_kb": round(file_path.stat().st_size / 1024, 2),
                "uploaded_at": doc["uploaded_at"],
                "status": doc["status"]
            })

    return {
        "total_documents": len(document_list),
        "documents": document_list
    }


# DELETE DOCUMENT
@app.delete("/documents/{filename}")
def delete_document(filename: str):
    global pdf_processed

    file_path = UPLOAD_DIR / filename

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path.unlink()

    try:
        remaining_pdfs = list(UPLOAD_DIR.glob("*.pdf"))

        chunks = rebuild_vector_store(remaining_pdfs)

        pdf_processed = len(remaining_pdfs) > 0

        return {
            "message": "Document deleted and knowledge base updated!",
            "filename": filename,
            "remaining_documents": len(remaining_pdfs),
            "chunks_in_database": chunks
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Document deleted, but FAISS rebuild failed: {str(e)}"
        )


# UPLOAD PDF
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    global uploaded_pdf_path, pdf_processed

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    content = await file.read()

    # Maximum upload size: 100 MB
    if len(content) > 100 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="PDF must be smaller than 100 MB."
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    safe_name = Path(file.filename).name
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"

    file_path = UPLOAD_DIR / unique_name
    file_path.write_bytes(content)

    uploaded_pdf_path = file_path
    pdf_processed = False

    # Add document to registry
    documents.append({
        "id": unique_name,
        "filename": safe_name,
        "path": str(file_path),
        "uploaded_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Uploaded"
    })


    return {
        "message": "PDF uploaded successfully!",
        "filename": safe_name,
        "status": "success"
    }


# PROCESS PDF
@app.post("/process")
def process_document():
    global pdf_processed

    if uploaded_pdf_path is None:
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF first."
        )

    try:
        chunks = process_pdf(str(uploaded_pdf_path))
        pdf_processed = True
         # Update document status
        for doc in documents:
            if doc["path"] == str(uploaded_pdf_path):
             doc["status"] = "Processed"
             break

        return {
            "message": "PDF processed successfully!",
            "chunks_created": chunks,
            "status": "success"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"PDF processing failed: {str(e)}"
        )


# ASK QUESTIONS
@app.post("/ask")
def ask_document(request: QuestionRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    if not pdf_processed:
        raise HTTPException(
            status_code=400,
            detail="Please upload and process a PDF first."
        )

    try:
        result = ask_question(request.question)

        return {
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {str(e)}"
        )
