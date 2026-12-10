"""Cascading ``__register__`` hooks that wire the app up on boot."""

from collections.abc import Callable
from functools import wraps
from importlib import import_module
from pathlib import Path
from pkgutil import iter_modules
from sys import modules
from types import ModuleType
from typing import overload

from fastapi import APIRouter, FastAPI

type AppComponent = FastAPI | APIRouter

type RootHook = Callable[[], FastAPI]
type AppHook = Callable[[FastAPI], AppComponent]
type RouterHook = Callable[[APIRouter], APIRouter]

type Loader = Callable[[ModuleType], list[ModuleType]]


def _submodules(module: ModuleType, *, packages_only: bool) -> list[ModuleType]:
    """Import a package's direct submodules, skipping ``__main__``."""
    if module.__file__ is None:
        raise RuntimeError(f"Cannot cascade from namespace package {module.__name__!r}")
    directory = Path(module.__file__).parent
    return [
        import_module(f"{module.__name__}.{name}")
        for _, name, is_package in iter_modules([str(directory)])
        if name != "__main__" and (is_package or not packages_only)
    ]


def import_packages(module: ModuleType) -> list[ModuleType]:
    """Import a package's subpackages."""
    return _submodules(module, packages_only=True)


def import_all(module: ModuleType) -> list[ModuleType]:
    """Import a package's subpackages and modules."""
    return _submodules(module, packages_only=False)


def register(module: ModuleType, parent: AppComponent) -> None:
    """Invoke a module's ``__register__`` hook, if it defines one."""
    hook = getattr(module, "__register__", None)
    if hook is None:
        return
    try:
        hook(parent)
    except Exception as error:
        error.add_note(f"while registering {module.__name__}")
        raise


def _wrap[**P, R: AppComponent](hook: Callable[P, R], loader: Loader) -> Callable[P, R]:
    """Wrap a hook so its returned component cascades to submodules."""

    @wraps(hook)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        component = hook(*args, **kwargs)
        for submodule in loader(modules[hook.__module__]):
            register(submodule, component)
        return component

    return wrapper


@overload
def cascade(hook: RootHook, loader: Loader = ...) -> RootHook: ...
@overload
def cascade(hook: AppHook, loader: Loader = ...) -> AppHook: ...
@overload
def cascade(hook: RouterHook, loader: Loader = ...) -> RouterHook: ...
def cascade[**P, R: AppComponent](
    hook: Callable[P, R], loader: Loader = import_packages
) -> Callable[P, R]:
    """Cascade a hook's returned component to its package's subpackages."""
    return _wrap(hook, loader)


@overload
def cascade_all(hook: RootHook) -> RootHook: ...
@overload
def cascade_all(hook: AppHook) -> AppHook: ...
@overload
def cascade_all(hook: RouterHook) -> RouterHook: ...
def cascade_all[**P, R: AppComponent](hook: Callable[P, R]) -> Callable[P, R]:
    """Cascade to every submodule, not just subpackages."""
    return _wrap(hook, import_all)
