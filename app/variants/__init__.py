"""A control bar for trying design options on a page."""

from collections.abc import Mapping
from pathlib import Path
from typing import Annotated, Self

import yaml
from fastapi import Depends, FastAPI, Request
from markupsafe import Markup
from pydantic import Field, ValidationError, model_validator

from app import hook, templating
from app.models import ClosedModel, Slug

templating.register("variants", "app.variants", "templates")


@hook.cascade
def __register__(app: FastAPI) -> FastAPI:
    return app


ROUND_PARAM = "round"


class Option(ClosedModel):
    type Id = Slug

    id: Id
    label: str


class Axis(ClosedModel):
    type Id = Slug

    id: Id
    label: str
    options: tuple[Option, ...] = Field(min_length=2)
    reload: bool = False

    @model_validator(mode="after")
    def _check(self) -> Self:
        if self.id == ROUND_PARAM:
            raise ValueError(f"axis id {ROUND_PARAM!r} is reserved")
        ids = [o.id for o in self.options]
        if len(set(ids)) < len(ids):
            raise ValueError(f"axis {self.id!r} repeats an option id")
        return self


class Round(ClosedModel):
    type Id = Slug

    id: Id
    title: str
    axes: tuple[Axis, ...]

    @model_validator(mode="after")
    def _check(self) -> Self:
        ids = [a.id for a in self.axes]
        if len(set(ids)) < len(ids):
            raise ValueError(f"round {self.id!r} repeats an axis id")
        return self


ROUNDS_DIR = Path(__file__).parent / "assets" / "rounds"


def load_rounds() -> tuple[Round, ...]:
    """Every round, in file-name order."""
    return tuple(_load_round(spec) for spec in sorted(ROUNDS_DIR.glob("*.yaml")))


def _load_round(spec: Path) -> Round:
    try:
        return Round(id=spec.stem, **(yaml.safe_load(spec.read_text()) or {}))
    except (yaml.YAMLError, ValidationError) as error:
        error.add_note(f"in round {spec}")
        raise


type Rounds = Annotated[tuple[Round, ...], Depends(load_rounds)]


class Selection(ClosedModel):
    """The round shown, and the option selected on each of its axes."""

    round: Round
    options: Mapping[Axis.Id, Option.Id]

    @property
    def query_params(self) -> dict[str, str]:
        return {ROUND_PARAM: self.round.id, **self.options}

    @property
    def attributes(self) -> Markup:
        """The ``data-*`` attributes for ``<html>``."""
        return Markup(" ").join(
            Markup('data-{}="{}"').format(axis, option)
            for axis, option in self.options.items()
        )


def select(rounds: Rounds, request: Request) -> Selection | None:
    """Read the round and options from the query string, falling back to defaults."""
    if not rounds:
        return None
    query = request.query_params
    by_id = {r.id: r for r in rounds}
    round = by_id.get(query.get(ROUND_PARAM, ""), rounds[-1])
    options = {}
    for axis in round.axes:
        ids = [o.id for o in axis.options]
        value = query.get(axis.id)
        options[axis.id] = value if value in ids else ids[0]
    return Selection(round=round, options=options)


class _Design(ClosedModel):
    """The rounds on offer and the selection among them."""

    rounds: Rounds
    selection: Annotated[Selection | None, Depends(select)]


type Design = Annotated[_Design, Depends()]
