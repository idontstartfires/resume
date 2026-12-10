"""Which content goes into a resume."""

from collections.abc import Mapping
from typing import Any

from pydantic import Field, model_validator

from app.models import ClosedModel

from .models import Id, Tag


class SectionSpec(ClosedModel):
    name: Id
    title: str | None = None
    include: tuple[Id, ...] | None = None
    tags: frozenset[Tag] | None = None
    highlights: Mapping[Id, tuple[Id, ...]] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def _shorthand(cls, value: Any) -> Any:
        if isinstance(value, str):
            return {"name": value}
        if isinstance(value, dict) and len(value) == 1 and "name" not in value:
            ((name, options),) = value.items()
            return {"name": name, **(options or {})}
        return value


class Manifest(ClosedModel):
    title: str | None = None
    sections: tuple[SectionSpec, ...]
