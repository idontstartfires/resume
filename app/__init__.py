from fastapi import FastAPI

from app import hook


@hook.cascade
def serve(*args, **kwargs) -> FastAPI:
    app = FastAPI()
    return app
