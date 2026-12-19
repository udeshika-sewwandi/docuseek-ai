import pymupdf
import re

def extract_pdf_text(pdf_path):

    extracted_pages = []

    with pymupdf.open(pdf_path) as doc:

        for page_number, page in enumerate(doc, start=1):

            raw_text = page.get_text("text")

            cleaned_text = clean_text(raw_text)

            if not cleaned_text:
                continue

            extracted_pages.append({
                "page_number": page_number,
                "text": cleaned_text
            })

    return extracted_pages

def clean_text(text):

    # 1. Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # 2. Remove unnecessary spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # 3. Remove spaces at the beginning and end of lines
    text = "\n".join(
        line.strip() for line in text.split("\n")
    )

    # 4. Replace 3 or more consecutive newlines
    # with 2 newlines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # 5. Remove leading and trailing whitespace
    text = text.strip()

    return text

def fix_hyphenation(text):

    text = re.sub(
        r"(\w+)-\n(\w+)",
        r"\1\2",
        text
    )

    return text

docs = [
    "sample_documents/wellarchitected-framework.pdf",
    "sample_documents/NIST.AI.100-1.pdf",
]

for doc in docs:
    pages = extract_pdf_text(doc)
    for page in pages:
        if(page["page_number"] < 5):
            print(f"Page {page['page_number']} text:")
            print(page["text"])