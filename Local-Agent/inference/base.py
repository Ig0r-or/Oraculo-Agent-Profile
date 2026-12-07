from abc import ABC, abstractmethod
from typing import Literal

from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class InferenceRuntime(ABC):

    @abstractmethod
    def health(self) -> bool:
        """Verifica se o servidor de inferência está disponível."""
        pass

    @abstractmethod
    def chat(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> str:
        """Envia mensagens ao modelo e retorna a resposta."""
        pass

    @abstractmethod
    def close(self) -> None:
        """Libera os recursos do cliente."""
        pass