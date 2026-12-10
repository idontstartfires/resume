import os
import re
from collections.abc import Callable, Iterable
from fnmatch import translate
from pathlib import Path
from typing import TypedDict, Unpack

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles as _StaticFiles

DEFAULT_EXCLUDE = ("*.py",)

ALWAYS_HIDDEN = frozenset({"__pycache__"})

type DirectoryParameter = os.PathLike[str] | str | None


class _StaticFilesKwargs(TypedDict, total=False):
    """Keyword arguments accepted by Starlette's ``StaticFiles`` constructor."""

    packages: list[str | tuple[str, str]] | None
    html: bool
    check_dir: bool
    follow_symlink: bool


class StaticFiles(_StaticFiles):
    """Serve a directory, hiding files that match ``exclude``."""

    def __init__(
        self,
        *,
        directory: DirectoryParameter = None,
        exclude: Iterable[str] = DEFAULT_EXCLUDE,
        **kwargs: Unpack[_StaticFilesKwargs],
    ) -> None:
        super().__init__(directory=directory, **kwargs)
        patterns = list(exclude)
        self._exclude: re.Pattern[str] | None = (
            re.compile("|".join(map(translate, patterns))) if patterns else None
        )

    def lookup_path(self, path: str) -> tuple[str, os.stat_result | None]:
        if ALWAYS_HIDDEN.intersection(Path(path).parts):
            return "", None
        if self._exclude is not None and self._exclude.match(path):
            return "", None
        return super().lookup_path(path)


def serve(
    file: str,
    *,
    path: str | None = None,
    name: str | None = None,
    **kwargs: Unpack[_StaticFilesKwargs],
) -> Callable[[FastAPI], FastAPI]:
    """Return a ``__register__`` hook that mounts ``file``'s directory."""
    directory = Path(file).parent
    mount_at = path or f"/{directory.name}"
    mount_name = name or directory.name

    def __register__(parent: FastAPI) -> FastAPI:
        parent.mount(
            mount_at,
            StaticFiles(directory=directory, **kwargs),
            name=mount_name,
        )
        return parent

    return __register__
