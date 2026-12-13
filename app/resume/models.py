"""Schema for resume content."""

import re
from datetime import date, datetime
from typing import Annotated, Self

from pydantic import BeforeValidator, Field, HttpUrl, StringConstraints, model_validator

from app.models import ClosedModel, Slug

type Id = Slug
type Tag = Id
type Inline = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

_YEAR_MONTH = re.compile(r"(\d{4})-(\d{2})")


def _parse_month(value: object) -> date:
    match value:
        case datetime():
            pass
        case date() if value.day == 1:
            return value
        case date():
            raise ValueError(f"expected YYYY-MM, got a full date {value}")
        case str() if m := _YEAR_MONTH.fullmatch(value.strip()):
            return date(int(m[1]), int(m[2]), 1)
    raise ValueError(f"expected YYYY-MM, got {value!r}")


type Month = Annotated[date, BeforeValidator(_parse_month)]


def _check_period(start: date | None, end: date | None) -> None:
    if start and end and end < start:
        raise ValueError(f"end {end:%Y-%m} is before start {start:%Y-%m}")


class Highlight(ClosedModel):
    id: Id
    text: Inline
    category: Inline | None = None
    tags: frozenset[Tag] = frozenset()


class Item(ClosedModel):
    """Base for anything listed in a section."""

    id: Id
    tags: frozenset[Tag] = frozenset()

    def sort_key(self) -> tuple[date, ...]:
        """Key for newest-first ordering; empty for undated items."""
        return ()


class Highlighted(Item):
    highlights: tuple[Highlight, ...] = ()

    @model_validator(mode="after")
    def _unique_highlights(self) -> Self:
        seen: set[str] = set()
        for h in self.highlights:
            if h.id in seen:
                raise ValueError(f"duplicate highlight id {h.id!r}")
            seen.add(h.id)
        return self

    @property
    def highlight_groups(self) -> tuple[tuple[str | None, tuple[Highlight, ...]], ...]:
        """Highlights by category, in order of each category's first appearance."""
        groups: dict[str | None, list[Highlight]] = {}
        for h in self.highlights:
            groups.setdefault(h.category, []).append(h)
        return tuple((category, tuple(hs)) for category, hs in groups.items())


class Role(ClosedModel):
    title: Inline
    start: Month
    end: Month | None = None

    @model_validator(mode="after")
    def _period(self) -> Self:
        _check_period(self.start, self.end)
        return self


class Job(Highlighted):
    company: Inline
    location: Inline | None = None
    roles: tuple[Role, ...] = Field(min_length=1)
    summary: Inline | None = None

    @property
    def start(self) -> date:
        return min(r.start for r in self.roles)

    @property
    def end(self) -> date | None:
        ends = [r.end for r in self.roles if r.end]
        if len(ends) < len(self.roles):
            return None
        return max(ends)

    def sort_key(self) -> tuple[date, ...]:
        return (self.end or date.max, self.start)


class Education(Highlighted):
    institution: Inline
    credential: Inline
    details: tuple[Inline, ...] = ()
    location: Inline | None = None
    start: Month | None = None
    end: Month | None = None

    @model_validator(mode="after")
    def _period(self) -> Self:
        _check_period(self.start, self.end)
        return self

    def sort_key(self) -> tuple[date, ...]:
        return (self.end or date.max, self.start or date.min)


class SkillGroup(Item):
    name: Inline
    skills: tuple[Inline, ...]


class Project(Item):
    name: Inline
    summary: Inline
    url: HttpUrl | None = None


class Link(ClosedModel):
    label: Inline
    url: HttpUrl

    @property
    def display(self) -> str:
        return f"{self.host}{self.url.path.removesuffix('/')}"

    @property
    def host(self) -> str:
        return self.url.host.removeprefix("www.")


class Profile(ClosedModel):
    name: str
    headline: Inline | None = None
    summary: Inline | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    links: tuple[Link, ...] = ()
