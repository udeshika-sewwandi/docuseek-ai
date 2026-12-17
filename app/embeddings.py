
from sentence_transformers import SentenceTransformer
import numpy as np

# Load the embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

sentences = [
    "Employees are entitled to annual leave.",
    "Workers can take vacation days.",
    "The database is backed up every night."
]

def cosine_similarity(vector_a, vector_b):
    numerator = np.dot(vector_a, vector_b)

    denominator = (
        np.linalg.norm(vector_a) *
        np.linalg.norm(vector_b)
    )

    return numerator / denominator

# Convert sentences into embeddings
embeddings = model.encode(
    sentences,
    convert_to_numpy=True
)

print("Number of sentences:", len(sentences))
print("Embedding shape:", embeddings.shape)

for sentence, vector in zip(sentences, embeddings):
    print("\nSentence:", sentence)
    print("First 10 vector values:", vector[:10])


# Calculate cosine similarities
similarity_1 = cosine_similarity(
    embeddings[0],
    embeddings[1]
)

similarity_2 = cosine_similarity(
    embeddings[0],
    embeddings[2]
)

print("\nAnnual leave vs vacation:")
print(round(float(similarity_1), 4))

print("\nAnnual leave vs database backup:")
print(round(float(similarity_2), 4))