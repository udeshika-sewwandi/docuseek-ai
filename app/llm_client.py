import requests

from app.config import OLLAMA_URL, MODEL_NAME


class LLMClient:

    def __init__(self):
        self.api_url = f"{OLLAMA_URL}/api/chat"
        self.model = MODEL_NAME

    def generate(self, system_prompt, user_prompt):

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0.2
            }
        }

        response = requests.post(
            self.api_url,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]