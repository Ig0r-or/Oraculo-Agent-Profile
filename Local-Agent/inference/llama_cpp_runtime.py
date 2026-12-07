from openai import OpenAI, APIError

from inference.base import InferenceRuntime, ChatMessage


class LlamaCppRuntime(InferenceRuntime):

    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float = 120.0,
    ):
        self.model = model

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

        except APIError:
            return False

    def chat(
        self,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        max_tokens: int = 512,
    ) -> str:

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    message.model_dump()
                    for message in messages
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )

            content = response.choices[0].message.content

            return content or ""

        except APIError as error:
            raise RuntimeError(
                f"Erro na comunicação com llama.cpp: {error}"
            ) from error

    def close(self) -> None:
        self.client.close()