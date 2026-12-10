"""HTTP routes for rendering resume variants."""

from fastapi import APIRouter, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app import templating, variants
from app.models import Slug

from . import LAYOUTS_DIR, DataError, build

templating.register("resume", "app.resume", "templates")

router = APIRouter()


def __register__(app: FastAPI) -> FastAPI:
    app.include_router(router)
    return app


@router.get("/")
def index() -> RedirectResponse:
    return RedirectResponse("/resume/default")


@router.get("/resume/{name}", response_class=HTMLResponse)
def resume(
    request: Request,
    name: Slug,
    design: variants.Design,
) -> HTMLResponse:
    if not (LAYOUTS_DIR / f"{name}.yaml").exists():
        raise HTTPException(404, f"no resume named {name!r}")
    try:
        resume = build(name)
    except DataError as e:
        raise HTTPException(500, str(e)) from e
    return templating.response(
        request, "resume/resume.html", context={"resume": resume, "design": design}
    )
