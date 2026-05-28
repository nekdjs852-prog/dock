import requests
import json

OLLAMA_URL = "http://localhost:11434"
MODEL_NAME = "qwen2.5:0.5b"


def ask(prompt: str) -> str:
    """Отправляет вопрос модели и возвращает ответ."""
    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        }
    )
    response.raise_for_status()
    return response.json()["response"]


def main():
    question = "Объясни простыми словами, что такое Docker контейнер?"
    print(f"Вопрос: {question}")
    print(f"Ответ: {ask(question)}")


if __name__ == "__main__":
    main()