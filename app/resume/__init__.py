"""Resume content pipeline."""

from fastapi import FastAPI

from app.hook import cascade_all
from app.paths import project_root

from .library import DataError as DataError
from .library import load_library, load_manifest
from .resolve import Resume, resolve

ROOT = project_root()
CONTENT_DIR = ROOT / "content"
LAYOUTS_DIR = CONTENT_DIR / "layouts"


def build(name: str = "default") -> Resume:
    """Load everything fresh and resolve the named resume variant."""
    return resolve(
        load_library(CONTENT_DIR), load_manifest(LAYOUTS_DIR / f"{name}.yaml")
    )


@cascade_all
def __register__(app: FastAPI) -> FastAPI:
    return app
