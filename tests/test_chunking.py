
from app.chunking import chunk_text


def test_chunking_creates_multiple_chunks():
    text = (
        "Employees receive annual leave. "
        "Employees receive sick leave. "
        "Employees can work remotely. "
        "Employees receive training."
    )

    chunks = chunk_text(
        text,
        source="policy.txt",
        chunk_size=65,
        chunk_overlap=25
    )

    assert len(chunks) > 1


def test_chunk_size_is_respected():
    text = (
        "This is a sentence about company policy. "
        "This is another sentence about employee benefits. "
        "This is a third sentence about working hours."
    )

    chunks = chunk_text(
        text,
        chunk_size=60,
        chunk_overlap=15
    )

    for chunk in chunks:
        assert chunk["metadata"]["char_count"] <= 60


def test_metadata_is_generated():
    chunks = chunk_text(
        "Employees receive annual leave.",
        source="employee_policy.txt"
    )

    assert chunks[0]["metadata"]["source"] == "employee_policy.txt"
    assert chunks[0]["metadata"]["chunk_index"] == 0


def test_invalid_overlap_is_rejected():
    try:
        chunk_text("Some text.", chunk_size=100, chunk_overlap=100)
        assert False, "Expected ValueError"
    except ValueError:
        pass
