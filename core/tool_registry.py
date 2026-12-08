
from typing import Callable, Any
from pydantic import BaseModel


class ToolDefinition(BaseModel):
    name: str
    description: str


class ToolRegistry:

    def __init__(self):
        self._tools = {}

    def register(
        self,
        definition: ToolDefinition,
        function: Callable,
        args_schema: type[BaseModel],
    ) -> None:

        if definition.name in self._tools:
            raise ValueError(
                f"Ferramenta já registrada: {definition.name}"
            )

        self._tools[definition.name] = {
            "definition": definition,
            "function": function,
            "args_schema": args_schema,
        }

    def get(self, name: str) -> dict | None:
        return self._tools.get(name)

    def list_tools(self) -> list[ToolDefinition]:
        return [
            tool["definition"]
            for tool in self._tools.values()
        ]

    def execute(self, name: str, arguments: dict) -> Any:

        tool = self.get(name)

        if tool is None:
            raise ValueError(
                f"Ferramenta não encontrada: {name}"
            )

        validated_args = tool["args_schema"].model_validate(
            arguments
        )

        return tool["function"](**validated_args.model_dump())

    def to_openai_tools(self) -> list[dict]:

        tools = []

        for tool in self._tools.values():

            definition = tool["definition"]
            args_schema = tool["args_schema"]

        tools.append({
            "type": "function",
            "function": {
                "name": definition.name,
                "description": definition.description,
                "parameters": args_schema.model_json_schema(),
            },
        })

        return tools
