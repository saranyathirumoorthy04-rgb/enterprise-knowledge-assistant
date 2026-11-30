from rag_pipeline import process_pdf, ask_question

pdf_path = "data/eka.pdf"

print("Processing PDF...")

chunks = process_pdf(pdf_path)

print(f"PDF processed successfully! Created {chunks} chunks.")

print("\nAsking a question...")

result = ask_question("How many days of annual leave do employees receive?")

print("\nAnswer:")
print(result["answer"])

print("\nSources:")
for source in result["sources"]:
    print(source)