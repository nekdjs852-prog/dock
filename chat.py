import requests
import json
import sys

OLLAMA_URL = "http://localhost:11434"
MODEL_NAME = "qwen2.5:0.5b"


def get_available_models() -> list[str]:
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        if response.status_code == 200:
            models_data = response.json().get("models", [])
            return [model["name"] for model in models_data]
    except Exception:
        pass
    return []


def chat_stream(messages: list[dict], model: str) -> str:
    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": model,
            "messages": messages,
            "stream": True
        },
        stream=True
    )
    response.raise_for_status()
    
    full_response = ""
    for line in response.iter_lines():
        if line:
            data = json.loads(line.decode('utf-8'))
            token = data.get("message", {}).get("content", "")
            print(token, end="", flush=True)
            full_response += token
            
    print()
    return full_response


def main():
    print("=" * 60)
    print("   Интерактивный клиент Ollama (Qwen) с настройками")
    print("=" * 60)

    models = get_available_models()
    selected_model = MODEL_NAME
    if models:
        print("\nДоступные локальные модели:")
        for idx, model in enumerate(models, 1):
            print(f"  {idx}. {model}")
        try:
            choice = input(f"Выберите модель (1-{len(models)}) [1]: ").strip()
            if choice:
                selected_model = models[int(choice) - 1]
        except (ValueError, IndexError):
            print(f"Некорректный выбор. Используется модель по умолчанию: {selected_model}")
    else:
        print(f"\n[ПРЕДУПРЕЖДЕНИЕ] Не удалось получить список моделей от Ollama.")
        print(f"Будет использовано имя по умолчанию: {selected_model}")

    print(f"Используется модель: {selected_model}")

    roles = {
        "1": {
            "name": "Полезный ассистент (Default)",
            "prompt": "Ты — полезный ассистент. Отвечай на русском языке. Давай краткие и понятные ответы."
        },
        "2": {
            "name": "Код-ревьюер (Code Reviewer)",
            "prompt": "Ты — опытный Python-разработчик. Когда тебе показывают код, ты находишь ошибки, предлагаешь улучшения и объясняешь почему. Отвечай на русском."
        },
        "3": {
            "name": "Преподаватель информатики (Teacher)",
            "prompt": "Ты — преподаватель информатики. Объясняешь сложные концепции простыми словами с примерами из реальной жизни. Используй аналогии. Отвечай на русском."
        },
        "4": {
            "name": "Переводчик (Translator)",
            "prompt": "Ты — профессиональный переводчик. Переводи текст с русского на английский и наоборот. Предлагай альтернативные варианты перевода. Объясняй нюансы."
        }
    }

    print("\nДоступные роли:")
    for key, role in roles.items():
        print(f"  {key}. {role['name']}")
    
    selected_role_key = "1"
    try:
        role_choice = input(f"Выберите роль (1-4) [1]: ").strip()
        if role_choice in roles:
            selected_role_key = role_choice
    except Exception:
        pass
    
    selected_role = roles[selected_role_key]
    print(f"Выбрана роль: {selected_role['name']}")

    stream_choice = input("\nВключить стриминг ответов (пословный вывод)? (y/n) [y]: ").strip().lower()
    use_streaming = stream_choice not in ("n", "no", "нет", "0")
    print(f"Режим стриминга: {'ВКЛЮЧЕН' if use_streaming else 'ВЫКЛЮЧЕН'}")

    print("\n" + "=" * 60)
    print("Начало чата. Введите 'выход', 'exit' или 'quit' для завершения.")
    print("=" * 60)

    messages = [
        {
            "role": "system",
            "content": selected_role["prompt"]
        }
    ]

    while True:
        try:
            user_input = input("\nТы: ").strip()
        except KeyboardInterrupt:
            print("\nЗавершение чата.")
            break

        if not user_input:
            continue

        if user_input.lower() in ("выход", "exit", "quit"):
            print("Завершение чата.")
            break

        messages.append({"role": "user", "content": user_input})

        try:
            if use_streaming:
                print("\nQwen: ", end="", flush=True)
                answer = chat_stream(messages, selected_model)
            else:
                response = requests.post(
                    f"{OLLAMA_URL}/api/chat",
                    json={
                        "model": selected_model,
                        "messages": messages,
                        "stream": False
                    }
                )
                response.raise_for_status()
                answer = response.json()["message"]["content"]
                print(f"\nQwen: {answer}")

            messages.append({"role": "assistant", "content": answer})

        except requests.exceptions.ConnectionError:
            print("\n[ОШИБКА] Не удалось подключиться к Ollama.")
            print("Убедись, что контейнер запущен: docker ps")
            messages.pop()

        except Exception as e:
            print(f"\n[ОШИБКА] {e}")
            messages.pop()


if __name__ == "__main__":
    main()