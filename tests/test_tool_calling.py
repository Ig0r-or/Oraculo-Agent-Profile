
from core.tool_registry import ToolRegistry, ToolDefinition
from tools.datetime_tool import (
    get_current_datetime,
    DateTimeArgs,
)

from inference.llama_cpp_runtime import LlamaCppRuntime

import os
from dotenv import load_dotenv


def main():

    load_dotenv()

    # 1. Registrar ferramentas
    registry = ToolRegistry()

    definition = ToolDefinition(
        name="get_current_datetime",
        description="Retorna a data e hora atual do sistema.",
    )

    registry.register(
        definition=definition,
        function=get_current_datetime,
        args_schema=DateTimeArgs,
    )

    # 2. Obter ferramentas no formato OpenAI
    tools = registry.to_openai_tools()

    # 3. Conectar ao runtime
    runtime = LlamaCppRuntime(
        base_url="http://127.0.0.1:8080/v1",
        api_key=os.getenv("LLAMA_CPP_API_KEY", "local-no-key"),
        model="local-model",
    )

    try:

        # 4. Solicitar uma ferramenta ao modelo
        messages = [
            {
                "role": "system",
                "content": (
                    "Você é um agente local. "
                    "Utilize as ferramentas disponíveis "
                    "quando forem necessárias."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Que dia é hoje e qual é o horário atual? "
                    "Consulte a ferramenta disponível."
                ),
            },
        ]

        print("\nEnviando solicitação a Oráculo...\n")

        response = runtime.chat_with_tools(
            messages=messages,
            tools=tools,
        )

        print("--- Resposta do modelo ---")
        print("Conteúdo:", response.content)
        print("Motivo:", response.finish_reason)

        print("\n--- Tool Calls ---")

        for call in response.tool_calls:
            print("ID:", call.id)
            print("Ferramenta:", call.name)
            print("Argumentos:", call.arguments)

    finally:
        runtime.close()


if __name__ == "__main__":
    main()
