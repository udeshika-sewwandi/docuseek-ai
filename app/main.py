from app.llm_client import LLMClient

SYSTEM_PROMPT = """
You are DocuSeek AI, an intelligent
document assistant.

Answer clearly and accurately.

If information is missing, say so.
Do not invent facts.
"""

def main():
    llm = LLMClient()

    print("Welcome to DocuSeek AI!")
    print("Ask a question. Type 'exit' to quit.")

    while True:

        question = input("\nYou: ")

        if question.lower() == "exit":
            break

        try:

            answer = llm.generate(
                SYSTEM_PROMPT,
                question
            )

            print("\nDocuSeek AI:", answer)

        except requests.RequestException as error:
            print("LLM request failed:", error)


if __name__ == "__main__":
    import requests
    main()

