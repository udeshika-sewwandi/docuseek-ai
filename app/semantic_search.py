
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer
from app.chunking import chunk_text


class SemanticSearch:

    def __init__(self,
                 chunk_size=500,
                chunk_overlap=80):
        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )

        self.documents = self._load_documents(chunk_size, chunk_overlap)

        # Generate embeddings for all documents
        self.document_embeddings = self.model.encode(
            [doc["content"] for doc in self.documents],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    def _load_documents(self, chunk_size, chunk_overlap):
        file_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "knowledge_base.txt"
        )

        content = file_path.read_text(encoding="utf-8")

        return chunk_text(
            content,
            source=file_path.name,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        # Each paragraph becomes one document chunk
        #return [
         #   paragraph.strip()
          #  for paragraph in content.split("\n\n")
           # if paragraph.strip()
        #]

    def search(
        self,
        query,
        top_k=3,
        min_score=0.25
    ):

        query_embedding = self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        scores = self.document_embeddings @ query_embedding

        ranked_indices = np.argsort(scores)[::-1]

        results = []

        for index in ranked_indices:

            score = float(scores[index])

            # Ignore results below the relevance threshold.
            if score < min_score:
                continue

            document = self.documents[index]

            results.append({
                "content": document["content"],
                "score": score,
                "metadata": document["metadata"]
            })

            if len(results) == top_k:
                break

        return results


if __name__ == "__main__":

    search_engine = SemanticSearch()

    questions = [
        "How many vacation days do I get?",
        "Can I work from home?",
        "What are the normal working hours?",
        "Does the company pay for employee training?",
        "What leave can I take if I am sick, and how many days am I entitled to?"
    ]

    for question in questions:

        print("\nQuestion:", question)
        print("=" * 70)

        results = search_engine.search(
            question,
            top_k=3,
            min_score=0.25
        )

        if not results:
            print("No sufficiently relevant documents found.")
            continue

        for result in results:
            print(f"\nScore: {result['score']:.4f}")
            print("Source:", result["metadata"]["source"])
            print("Chunk:", result["metadata"]["chunk_index"])
            print("Content:", result["content"])

