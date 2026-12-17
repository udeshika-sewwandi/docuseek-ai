from unittest.mock import patch

from app.llm_client import LLMClient


def test_llm_generate():

    mock_response = {
        "message": {
            "content": "Amazon S3 is object storage."
        }
    }

    with patch("app.llm_client.requests.post") as mock_post:

        mock_post.return_value.json.return_value = mock_response
        mock_post.return_value.raise_for_status.return_value = None

        client = LLMClient()

        result = client.generate(
            "You are an assistant.",
            "What is Amazon S3?"
        )

        assert result == "Amazon S3 is object storage."