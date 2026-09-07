from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from app.api.routes import router
from app.core.errors import install_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Later: initialize a shared httpx client, Redis, metrics, and worker pool here.
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Mini LLM Gateway",
        version="0.1.0",
        description="A learning-oriented OpenAI-compatible gateway.",
        lifespan=lifespan,
    )
    install_exception_handlers(app)
    app.include_router(router)
    return app


app = create_app()

