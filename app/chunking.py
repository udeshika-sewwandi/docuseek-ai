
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

def chunk_document(
    pages,
    chunk_size=200,
    chunk_overlap=80
):

    full_text, page_ranges = combine_pages(pages)

    # Split into sentence-like units.
    # Keep sentence-ending punctuation.
    matches = list(
        re.finditer(
            r".+?(?:[.!?]+(?=\s|$)|$)",
            full_text,
            re.DOTALL
        )
    )

    units = []

    for match in matches:

        sentence = match.group().strip()

        if sentence:

            # Find the actual text position.
            start = match.start()
            end = match.end()

            units.append({
                "text": sentence,
                "start": start,
                "end": end
            })

    chunks = []
    current_units = []
    current_length = 0

    for unit in units:

        additional_length = (
            len(unit["text"]) + 1
            if current_units
            else len(unit["text"])
        )

        if (
            current_units
            and current_length + additional_length > chunk_size
        ):

            chunks.append(current_units)

            # Retain previous sentences for overlap.
            overlap_units = []
            overlap_length = 0

            for previous in reversed(current_units):

                additional = (
                    len(previous["text"])
                    + (1 if overlap_units else 0)
                )

                if overlap_length + additional > chunk_overlap:
                    break

                overlap_units.insert(0, previous)
                overlap_length += additional

            current_units = overlap_units
            current_length = overlap_length

        current_units.append(unit)

        current_length += (
            len(unit["text"])
            + (1 if len(current_units) > 1 else 0)
        )

    if current_units:
        chunks.append(current_units)

    results = []

    for index, chunk_units in enumerate(chunks):

        chunk_text_value = " ".join(
            unit["text"] for unit in chunk_units
        )

        start = min(unit["start"] for unit in chunk_units)
        end = max(unit["end"] for unit in chunk_units)

        source_pages = get_chunk_pages(
            start,
            end,
            page_ranges
        )

        results.append({
            "chunk_index": index,
            "text": chunk_text_value,
            "page_numbers": source_pages,
            "start": start,
            "end": end
        })

    return results

def combine_pages(pages):

    full_text = ""
    page_ranges = []

    for page in pages:

        start = len(full_text)

        full_text += page["text"] + "\n\n"

        end = len(full_text)

        page_ranges.append({
            "page_number": page["page_number"],
            "start": start,
            "end": end
        })

    return full_text, page_ranges

def get_chunk_pages(
    chunk_start,
    chunk_end,
    page_ranges
):

    page_numbers = []

    for page in page_ranges:

        if (
            chunk_start < page["end"]
            and chunk_end > page["start"]
        ):

            page_numbers.append(
                page["page_number"]
            )

    return page_numbers
