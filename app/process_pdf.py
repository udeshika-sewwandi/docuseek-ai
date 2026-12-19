import os
from app.pdf_extraction import extract_pdf_text
from app.chunking import chunk_document

def process_pdf(pdf_path):

    pages = extract_pdf_text(pdf_path)

    chunks = chunk_document(
        pages,
        chunk_size=500,
        chunk_overlap=100
    )

    document_name = os.path.basename(pdf_path)

    document_id = os.path.splitext(
        document_name
    )[0]

    final_chunks = []

    for chunk in chunks:

        final_chunks.append({
            "document_id": document_id,
            "source": document_name,
            "chunk_index": chunk["chunk_index"],
            "page_numbers": chunk["page_numbers"],
            "text": chunk["text"]
        })

    return final_chunks


docs = [
    "sample_documents/wellarchitected-framework.pdf",
    "sample_documents/NIST.AI.100-1.pdf",
]

for doc in docs:
    chunks = process_pdf(
        doc
    )

    for chunk in chunks[:10]:

        print("\nChunk:", chunk["chunk_index"])
        print("Source:", chunk["source"])
        print("Pages:", chunk["page_numbers"])
        print("Text:", chunk["text"])