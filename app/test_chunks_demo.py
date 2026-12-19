
from pathlib import Path
from app.chunking import chunk_text

file_path = Path("data/knowledge_base.txt")
text = file_path.read_text(encoding="utf-8")

chunks = chunk_text(
    text,
    source=file_path.name,
    chunk_size=200,
    chunk_overlap=100
)

for chunk in chunks:
    print("\n" + "=" * 70)
    print("Chunk index:", chunk["metadata"]["chunk_index"])
    print("Source:", chunk["metadata"]["source"])
    print("Characters:", chunk["metadata"]["char_count"])
    print("Content:", chunk["content"])

