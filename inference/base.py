from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Iterator, Literal
from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str
 
@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass
class ChatResponse:
    content: str | None = None
    tool_calls: list[ToolCall] = field(default_factory=list)
    finish_reason: str | None = None

@dataclass
class ChatMetrics:
    ttft_seconds: float = 0.0
    total_seconds: float = 0.0

    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None

    tokens_per_second: float | None = None
    finish_reason: str | None = None


class InferenceRuntime(ABC):

    @abstractmethod
    def health(self) -> bool:
        pass

    @abstractmethod
    def chat(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> str:
        pass

    @abstractmethod
    def chat_stream(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> Iterator[str]:
        pass

    @abstractmethod
    def close(self) -> None:
        pass