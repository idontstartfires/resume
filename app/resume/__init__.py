"""Resume content pipeline."""

from pathlib import Path

from fastapi import FastAPI

from app.hook import cascade_all

from .library import DataError as DataError
from .library import load_library, load_manifest
from .resolve import Resume, resolve

ROOT = Path(__file__).resolve().parents[2]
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
