from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from app.schemas.chat import ChatCompletionRequest


class ModelWorker(ABC):
    @abstractmethod
    async def generate(self, request: ChatCompletionRequest) -> str:
        """Return the complete generated text."""
        pass

    @abstractmethod
    async def generate_stream(
        self, request: ChatCompletionRequest
    ) -> AsyncIterator[str]:
        """Yield generated text deltas (not the accumulated text)."""
        if False:
            yield ""

