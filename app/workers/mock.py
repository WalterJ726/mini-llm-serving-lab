import asyncio
from collections.abc import AsyncIterator

from app.schemas.chat import ChatCompletionRequest
from app.workers.base import ModelWorker


class MockModelWorker(ModelWorker):
    async def generate(self, request: ChatCompletionRequest) -> str:
        last_user_content = ""

        for message in reversed(request.messages):
            if message.role == "user":
                last_user_content = message.content
                break

        content = (
            f"temperature: {request.temperature}, "
            f"max_tokens: {request.max_tokens}, "
            f"message: {last_user_content}"
        )

        return self._apply_stop(content, request.stop)

    async def generate_stream(
        self,
        request: ChatCompletionRequest,
    ) -> AsyncIterator[str]:
        content = await self.generate(request)

        for word in content.split():
            await asyncio.sleep(0.02)
            yield word + " "

    @staticmethod
    def _apply_stop(
        content: str,
        stop: str | list[str] | None,
    ) -> str:
        if stop is None:
            return content

        stop_sequences = [stop] if isinstance(stop, str) else stop

        earliest_position: int | None = None

        for stop_sequence in stop_sequences:
            position = content.find(stop_sequence)

            if position != -1:
                if earliest_position is None or position < earliest_position:
                    earliest_position = position

        if earliest_position is not None:
            return content[:earliest_position]

        return content
