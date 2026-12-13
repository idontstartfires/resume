from fastapi import FastAPI

from app import hook, reload


@hook.cascade
def serve(*args, **kwargs) -> FastAPI:
    app = FastAPI(lifespan=reload.lifespan)
    return app
