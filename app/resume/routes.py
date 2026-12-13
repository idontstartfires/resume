"""HTTP routes for rendering resume variants."""

from urllib.parse import urlencode

from fastapi import APIRouter, FastAPI, HTTPException, Request
from fastapi.responses import (
    HTMLResponse,
    PlainTextResponse,
    RedirectResponse,
    Response,
)

from app import templating, variants
from app.models import Slug

from . import LAYOUTS_DIR, DataError, build
from .pdf import ExportError, render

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
    preview: bool = False,
) -> HTMLResponse:
    if not (LAYOUTS_DIR / f"{name}.yaml").exists():
        raise HTTPException(404, f"no resume named {name!r}")
    try:
        resume = build(name)
    except DataError as e:
        raise HTTPException(500, str(e)) from e

    selection = design.selection
    if (
        selection
        and selection.round.id == "readability"
        and selection.options.get("skills-position") == "top"
    ):
        sections = tuple(
            sorted(resume.sections, key=lambda section: section.name != "skills")
        )
        resume = resume.model_copy(update={"sections": sections})

    print_url = request.url_for("resume_print", name=name)
    if selection:
        print_url = print_url.include_query_params(**selection.query_params)
    return templating.response(
        request,
        "resume/resume.html",
        context={
            "resume": resume,
            "design": design,
            "preview": preview,
            "print_url": print_url,
        },
    )


@router.get("/resume/{name}/print.pdf", response_class=Response)
async def resume_print(name: Slug, design: variants.Design) -> Response:
    if not (LAYOUTS_DIR / f"{name}.yaml").exists():
        raise HTTPException(404, f"no resume named {name!r}")
    query = urlencode(design.selection.query_params) if design.selection else ""
    try:
        pdf = (await render([name], query))[name]
    except ExportError as e:
        return PlainTextResponse(
            f"Could not render the print preview.\n\n{e}", status_code=503
        )
    return Response(
        pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{name}.pdf"',
            "Cache-Control": "no-store",
        },
    )
