"""Reload rendered pages when content or non-Python app files change."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import StreamingResponse
from watchfiles import Change, DefaultFilter, awatch

from app import hook, paths

ROOT = paths.project_root()
WATCH_DIRS = (ROOT / "app", ROOT / "content")
_DEFAULT_FILTER = DefaultFilter()
router = APIRouter()


def _reload_filter(change: Change, path: str) -> bool:
    return not path.endswith(".py") and _DEFAULT_FILTER(change, path)


class ReloadState:
    def __init__(self) -> None:
        self.condition = asyncio.Condition()
        self.generation = 0

    async def watch(self) -> None:
        async for changes in awatch(*WATCH_DIRS, watch_filter=_reload_filter):
            if changes:
                async with self.condition:
                    self.generation += 1
                    self.condition.notify_all()

    async def events(self) -> AsyncIterator[str]:
        generation = self.generation
        yield ": connected\n\n"
        while True:
            async with self.condition:
                while self.generation == generation:
                    await self.condition.wait()
                generation = self.generation
            yield f"event: reload\ndata: {generation}\n\n"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    state = ReloadState()
    app.state.reload = state
    task = asyncio.create_task(state.watch())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


@hook.cascade
def __register__(app: FastAPI) -> FastAPI:
    app.include_router(router)
    return app


@router.get("/reload/events", name="reload-events")
async def events(request: Request) -> StreamingResponse:
    return StreamingResponse(
        request.app.state.reload.events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
