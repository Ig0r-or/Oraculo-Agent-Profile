import os
import yaml

from dotenv import load_dotenv

from inference.base import ChatMessage
from inference.llama_cpp_runtime import LlamaCppRuntime


def load_settings():
    with open("config/settings.yaml", "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def main():

    load_dotenv()
    settings = load_settings()

    runtime_config = settings["runtime"]
    agent_config = settings["agent"]

    runtime = LlamaCppRuntime(
        base_url=runtime_config["base_url"],
        api_key=os.getenv("LLAMA_CPP_API_KEY", "local-no-key"),
        model=runtime_config["model"],
        timeout=runtime_config["timeout"],
    )

    print(f"\n{agent_config['name']} iniciado!")
    print(f"Runtime: {runtime_config['provider']}")
    print(f"Modelo: {runtime_config['model']}")

    if not runtime.health():
        print("\nErro: servidor llama.cpp indisponível.")
        runtime.close()
        return

    print("Conexão com o modelo estabelecida!")
    print("\nDigite 'sair' para encerrar.\n")

    messages = [
        ChatMessage(
            role="system",
            content="Você é o Local Agent, um assistente local."
        )
    ]

    try:
        while True:

            user_input = input("Você: ").strip()

            if user_input.lower() in ["sair", "exit", "quit"]:
                break

            if not user_input:
                continue

            messages.append(
                ChatMessage(
                    role="user",
                    content=user_input
                )
            )

            try:
                response = runtime.chat(
                    messages=messages,
                    temperature=agent_config["temperature"],
                    max_tokens=agent_config["max_tokens"],
                )

                messages.append(
                    ChatMessage(
                        role="assistant",
                        content=response
                    )
                )

                print(f"\nLocal Agent: {response}\n")

            except RuntimeError as error:
                print(f"\nFalha na inferência: {error}\n")

    finally:
        runtime.close()
        print("\nLocal Agent encerrado.")


if __name__ == "__main__":
    main()