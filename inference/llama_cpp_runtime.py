import time, json
from typing import Iterator
from inference.base import (
    InferenceRuntime,
    ChatMessage,
    ChatMetrics,
    ChatResponse,
    ToolCall,
)
from openai import APIConnectionError, APIError, OpenAI

from inference.base import (
    ChatMessage,
    ChatMetrics,
    InferenceRuntime,
)

class LlamaCppRuntime(InferenceRuntime):
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float = 120.0,
    ):
        self.model = model
        self.last_metrics = ChatMetrics()

        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key,
            timeout=timeout,
            max_retries=0,
        )

    def health(self) -> bool:
        try:
            self.client.models.list()
            return True
        except (APIError, APIConnectionError, OSError):
            return False

    def chat(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> str:
        start_time = time.perf_counter()
        self.last_metrics = ChatMetrics()

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[message.model_dump() for message in messages],
                temperature=temperature,
                max_tokens=max_tokens,
            )

            elapsed = time.perf_counter() - start_time
            usage = response.usage
            choice = response.choices[0] if response.choices else None

            completion_tokens = usage.completion_tokens if usage else None
            tokens_per_second = (
                completion_tokens / elapsed
                if completion_tokens is not None and elapsed > 0
                else None
            )

            self.last_metrics = ChatMetrics(
                ttft_seconds=elapsed,
                total_seconds=elapsed,
                prompt_tokens=usage.prompt_tokens if usage else None,
                completion_tokens=completion_tokens,
                total_tokens=usage.total_tokens if usage else None,
                tokens_per_second=tokens_per_second,
                finish_reason=choice.finish_reason if choice else None,
            )

            return (choice.message.content or "") if choice else ""

        except (APIError, APIConnectionError) as error:
            raise RuntimeError(
                f"Erro na comunicação com llama.cpp: {error}"
            ) from error

    def chat_stream(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> Iterator[str]:
        start_time = time.perf_counter()
        first_token_time: float | None = None

        prompt_tokens: int | None = None
        completion_tokens: int | None = None
        total_tokens: int | None = None
        finish_reason: str | None = None

        self.last_metrics = ChatMetrics()

        try:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=[message.model_dump() for message in messages],
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
                stream_options={"include_usage": True},
            )

            for chunk in stream:
                if getattr(chunk, "usage", None) is not None:
                    prompt_tokens = chunk.usage.prompt_tokens
                    completion_tokens = chunk.usage.completion_tokens
                    total_tokens = chunk.usage.total_tokens

                if not chunk.choices:
                    continue

                choice = chunk.choices[0]
                if choice.finish_reason is not None:
                    finish_reason = choice.finish_reason

                content = choice.delta.content
                if not content:
                    continue

                if first_token_time is None:
                    first_token_time = time.perf_counter()

                yield content

            end_time = time.perf_counter()
            total = end_time - start_time
            ttft = (first_token_time - start_time) if first_token_time is not None else total
            generation_time = max(total - ttft, 1e-6)

            tokens_per_second = (
                completion_tokens / generation_time
                if completion_tokens is not None
                else None
            )

            self.last_metrics = ChatMetrics(
                ttft_seconds=ttft,
                total_seconds=total,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                tokens_per_second=tokens_per_second,
                finish_reason=finish_reason,
            )

        except (APIError, APIConnectionError) as error:
            raise RuntimeError(
                f"Erro na comunicação com llama.cpp: {error}"
            ) from error

    def chat_with_tools(
        self,
        messages: list[dict],
        tools: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> ChatResponse:

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                temperature=temperature,
                max_tokens=max_tokens,
            )

            choice = response.choices[0]
            message = choice.message

            tool_calls = []

            if message.tool_calls:

                for call in message.tool_calls:

                    tool_calls.append(
                        ToolCall(
                            id=call.id,
                            name=call.function.name,
                            arguments=json.loads(
                                call.function.arguments
                            ),
                        )
                    )

            return ChatResponse(
                content=message.content,
                tool_calls=tool_calls,
                finish_reason=choice.finish_reason,
            )

        except APIError as error:
            raise RuntimeError(
                f"Erro na comunicação com llama.cpp: {error}"
            ) from error
        
    def close(self) -> None:
        self.client.close()