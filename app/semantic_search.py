
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


class SemanticSearch:

    def __init__(self):
        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )

        self.documents = self._load_documents()

        # Generate embeddings for all documents
        self.document_embeddings = self.model.encode(
            self.documents,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    def _load_documents(self):
        file_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "knowledge_base.txt"
        )

        content = file_path.read_text(encoding="utf-8")

        # Each paragraph becomes one document chunk
        return [
            paragraph.strip()
            for paragraph in content.split("\n\n")
            if paragraph.strip()
        ]

    def search(self, query, top_k=3):

        # Convert the user's question into an embedding
        query_embedding = self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        # Calculate cosine similarity against all document vectors
        scores = self.document_embeddings @ query_embedding

        # Get the indexes of the highest-scoring documents
        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []

        for index in top_indices:
            results.append({
                "text": self.documents[index],
                "score": float(scores[index])
            })

        return results


if __name__ == "__main__":

    search_engine = SemanticSearch()

    questions = [
        "How many vacation days do I get?",
        "Can I work from home?",
        "What is the company's weekly working schedule?",
        "Does the company support employee learning?",
        "Does the company provide health insurance?"
    ]

    for question in questions:

        print("\nQuestion:", question)
        print("-" * 60)

        results = search_engine.search(question, top_k=2)

        for result in results:
            print(f"Score: {result['score']:.4f}")
            print("Content:", result["text"])
