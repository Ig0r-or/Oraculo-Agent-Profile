import json
from core.tool_registry import ToolRegistry, ToolDefinition
from tools.datetime_tool import (
    get_current_datetime,
    DateTimeArgs,
)

def main():

    registry = ToolRegistry()

    datetime_definition = ToolDefinition(
        name="get_current_datetime",
        description="Retorna a data e hora atual do sistema.",
        parameters={
            "type": "object",
            "properties": {},
            "required": [],
        },
    )

    registry.register(
    definition=datetime_definition,
    function=get_current_datetime,
    args_schema=DateTimeArgs,
    )

    print("\n--- Ferramentas no formato OpenAI ---")

    openai_tools = registry.to_openai_tools()

    print(
        json.dumps(
            openai_tools,
            indent=4,
            ensure_ascii=False,
        )
    )
    
if __name__ == "__main__":
    main()