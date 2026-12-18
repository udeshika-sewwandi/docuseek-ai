
import re


def split_into_sentences(text):
    """Split text into sentence-like units."""
    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n")
        if paragraph.strip()
    ]

    sentences = []

    for paragraph in paragraphs:
        parts = re.split(r"(?<=[.!?])\s+", paragraph)

        for part in parts:
            part = part.strip()
            if part:
                sentences.append(part)

    return sentences


def split_long_sentence(sentence, chunk_size):
    """Split a sentence that exceeds the maximum chunk size."""
    words = sentence.split()
    pieces = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                pieces.append(current)

            # Handle an exceptionally long individual word.
            while len(word) > chunk_size:
                pieces.append(word[:chunk_size])
                word = word[chunk_size:]

            current = word

    if current:
        pieces.append(current)

    return pieces


def chunk_text(
    text,
    source="unknown",
    chunk_size=500,
    chunk_overlap=80
):
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be >= 0 and smaller than chunk_size"
        )

    sentences = split_into_sentences(text)

    # Ensure no individual unit is larger than chunk_size.
    units = []

    for sentence in sentences:
        if len(sentence) > chunk_size:
            units.extend(
                split_long_sentence(sentence, chunk_size)
            )
        else:
            units.append(sentence)

    chunks = []
    start = 0

    while start < len(units):
        current_units = []
        current_length = 0
        end = start

        while end < len(units):
            sentence = units[end]

            additional_length = (
                len(sentence) if not current_units
                else len(sentence) + 1
            )

            # Check if adding this sentence would exceed the chunk size.
            if (
                current_units
                and current_length + additional_length > chunk_size
            ):
                break

            current_units.append(sentence)
            current_length += additional_length
            end += 1

        content = " ".join(current_units)

        chunks.append({
            "content": content,
            "metadata": {
                "source": source,
                "chunk_index": len(chunks),
                "char_count": len(content)
            }
        })

        if end >= len(units):
            break

        # Select trailing sentences to carry into the next chunk.
        overlap_length = 0
        overlap_count = 0

        
        for sentence in reversed(current_units):

            # Never overlap the entire previous chunk.
            if overlap_count >= len(current_units) - 1:
                break

            additional_length = (
                len(sentence) if overlap_count == 0
                else len(sentence) + 1
            )

            if overlap_length + additional_length > chunk_overlap:
                break

            overlap_length += additional_length
            overlap_count += 1

        # Always advance, even if no sentence fits the overlap.
        start = end - overlap_count

    return chunks
