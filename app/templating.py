from collections.abc import Callable, Mapping

from fastapi.requests import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from jinja2 import Environment, FileSystemLoader, PackageLoader, PrefixLoader, Template
from starlette.background import BackgroundTask

from app.markup import inline as inline_markdown

type Header = str
type Headers = Mapping[Header, str]

type Context = dict[str, object]
type ContextProcessor = Callable[[Request], Context]

type Loader = FileSystemLoader | PackageLoader
type LoaderMap = dict[str, Loader]

_LOADERS: LoaderMap = {}
_LOADER = PrefixLoader(_LOADERS)


def register(prefix: str, module_or_directory: str, path: str = "."):
    """Register a module or directory under a prefix."""
    if "/" in module_or_directory:
        directory = module_or_directory + "/" + path
        _LOADERS[prefix] = FileSystemLoader(directory)
    else:
        _LOADERS[prefix] = PackageLoader(module_or_directory, path)


_ENV: Environment = Environment(loader=_LOADER, autoescape=True)
_ENV.filters |= {
    "md": inline_markdown,
    "bool": bool,
    "zip": zip,
    "tuple": tuple,
}

_TEMPLATES: Jinja2Templates = Jinja2Templates(env=_ENV)


def get(name: str) -> Template:
    return _TEMPLATES.get_template(name)


def response(
    request: Request,
    name: str,
    *,
    context: Context | None = None,
    status_code: int = 200,
    headers: Headers | None = None,
    media_type: str | None = None,
    background: BackgroundTask | None = None,
) -> HTMLResponse:
    return _TEMPLATES.TemplateResponse(
        request=request,
        name=name,
        context=context,
        status_code=status_code,
        headers=headers,
        media_type=media_type,
        background=background,
    )
