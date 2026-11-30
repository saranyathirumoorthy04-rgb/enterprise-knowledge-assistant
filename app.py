
import streamlit as st
import requests
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(
    page_title="Enterprise Knowledge Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Enterprise Knowledge Assistant")

st.write(
    "Upload company PDF documents and ask questions "
    "using AI-powered document search."
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_processed" not in st.session_state:
    st.session_state.pdf_processed = False

st.subheader("📚 Document Library")


st.subheader("📚 Document Library")

try:
    response = requests.get(
        f"{API_URL}/documents",
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    st.write(f"Total documents: {data['total_documents']}")

    if data["documents"]:

        for document in data["documents"]:

            filename = document["filename"]

            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(f"📄 {filename}")
                st.caption(f"Size: {document['size_kb']} KB")

            with col2:
                if st.button("🗑️ Delete", key=f"delete_{filename}"):

                    try:
                        delete_response = requests.delete(
                            f"{API_URL}/documents/{filename}",
                            timeout=300
                        )

                        delete_response.raise_for_status()

                        st.success("Document deleted successfully!")

                        st.session_state.pdf_processed = (
                            delete_response.json()["remaining_documents"] > 0
                        )

                        st.rerun()

                    except requests.exceptions.RequestException as e:
                        st.error(f"Deletion failed: {e}")

    else:
        st.info("No documents uploaded yet.")

except requests.exceptions.RequestException:
    st.warning("Unable to load the document library.")

# PDF Upload
st.subheader("Upload your document")

uploaded_file = st.file_uploader(
    "Upload your PDF document",
    type=["pdf"]
)

if uploaded_file is not None:

    if st.button("Process PDF"):

        try:
            with st.spinner("Uploading your PDF..."):

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )
                }

                upload_response = requests.post(
                    f"{API_URL}/upload",
                    files=files,
                    timeout=60
                )

                upload_response.raise_for_status()

            st.success("PDF uploaded successfully!")

            with st.spinner("Processing your document..."):

                process_response = requests.post(
                    f"{API_URL}/process",
                    timeout=300
                )

                process_response.raise_for_status()

                result = process_response.json()

                st.session_state.pdf_processed = True

                st.session_state.messages = []

                st.success(
                    f"PDF processed successfully! "
                    f"Created {result['chunks_created']} chunks."
                )

        except requests.exceptions.ConnectionError:
            st.error(
                "Cannot connect to FastAPI. "
                "Please make sure the backend is running."
            )

        except requests.exceptions.Timeout:
            st.error(
                "The request timed out. "
                "Please check the backend and try again."
            )

        except requests.exceptions.HTTPError as e:
            st.error(f"API Error: {e.response.text}")

        except Exception as e:
            st.error(f"Error: {e}")


# Chat section
st.subheader("💬 Ask your documents")

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if "sources" in message:

            st.write("**Sources:**")

            for source in message["sources"]:

                page = source.get("page", "Unknown")

                # Convert zero-based page to human-readable page
                if isinstance(page, int):
                    page = page + 1

                st.write(
                    f"📄 {source.get('source', 'Unknown')} "
                    f"— Page {page}"
                )


# Chat input
question = st.chat_input(
    "Ask a question about your documents..."
)

if question:

    if not st.session_state.pdf_processed:

        st.warning("Please upload and process a PDF first.")

    else:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner("Finding your answer..."):

                try:

                    response = requests.post(
                        f"{API_URL}/ask",
                        json={"question": question},
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                    answer = result["answer"]
                    sources = result["sources"]

                    st.write(answer)

                    st.write("**Sources:**")

                    for source in sources:

                        page = source.get("page", "Unknown")

                        if isinstance(page, int):
                            page = page + 1

                        st.write(
                            f"📄 {source.get('source', 'Unknown')} "
                            f"— Page {page}"
                        )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except requests.exceptions.ConnectionError:

                    st.error(
                        "Cannot connect to FastAPI. "
                        "Please check whether the backend is running."
                    )

                except requests.exceptions.Timeout:

                    st.error("Request timed out. Please try again.")

                except requests.exceptions.HTTPError as e:

                    st.error(f"API Error: {e.response.text}")

                except Exception as e:

                    st.error(f"Error: {e}")
