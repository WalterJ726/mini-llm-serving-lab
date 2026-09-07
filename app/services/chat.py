import json
import time
import uuid
from collections.abc import AsyncIterator

from app.schemas.chat import (
    ChatCompletionChoice,
    ChatCompletionChunk,
    ChatCompletionChunkChoice,
    ChatCompletionRequest,
    ChatCompletionResponse,
    CompletionMessage,
    DeltaMessage,
    TokenUsage,
)
from app.workers.base import ModelWorker
from app.workers.mock import MockModelWorker


def _new_completion_id() -> str:
    return f"chatcmpl-{uuid.uuid4().hex}"


def _count_tokens(text: str) -> int:
    # TODO(learner): use the model's tokenizer; splitting on whitespace is only a placeholder.
    return len(text.split())


class ChatService:
    def __init__(self, worker: ModelWorker) -> None:
        self.worker = worker

    async def complete(self, request: ChatCompletionRequest) -> ChatCompletionResponse:
        content = await self.worker.generate(request)
        prompt = "\n".join(message.content for message in request.messages)
        prompt_tokens = _count_tokens(prompt)
        completion_tokens = _count_tokens(content)

        return ChatCompletionResponse(
            id=_new_completion_id(),
            created=int(time.time()),
            model=request.model,
            choices=[
                ChatCompletionChoice(
                    index=0,
                    message=CompletionMessage(content=content),
                    finish_reason="stop",
                )
            ],
            usage=TokenUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=prompt_tokens + completion_tokens,
            ),
        )

    async def stream(self, request: ChatCompletionRequest) -> AsyncIterator[str]:
        completion_id = _new_completion_id()
        created = int(time.time())

        yield self._sse(
            ChatCompletionChunk(
                id=completion_id,
                created=created,
                model=request.model,
                choices=[
                    ChatCompletionChunkChoice(
                        index=0, delta=DeltaMessage(role="assistant")
                    )
                ],
            )
        )
        async for delta in self.worker.generate_stream(request):
            yield self._sse(
                ChatCompletionChunk(
                    id=completion_id,
                    created=created,
                    model=request.model,
                    choices=[
                        ChatCompletionChunkChoice(
                            index=0, delta=DeltaMessage(content=delta)
                        )
                    ],
                )
            )
        yield self._sse(
            ChatCompletionChunk(
                id=completion_id,
                created=created,
                model=request.model,
                choices=[
                    ChatCompletionChunkChoice(
                        index=0,
                        delta=DeltaMessage(),
                        finish_reason="stop",
                    )
                ],
            )
        )
        yield "data: [DONE]\n\n"

    @staticmethod
    def _sse(chunk: ChatCompletionChunk) -> str:
        payload = chunk.model_dump(exclude_none=True)
        return f"data: {json.dumps(payload, separators=(',', ':'))}\n\n"


_worker = MockModelWorker()
_service = ChatService(_worker)


def get_chat_service() -> ChatService:
    return _service

