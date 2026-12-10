"""Apply a manifest to the library."""

from collections.abc import Iterable

from app.models import ClosedModel

from .library import SECTIONS, DataError, Library
from .manifest import Manifest, SectionSpec
from .models import Highlight, Highlighted, Item, Profile, Tag


class Section(ClosedModel):
    name: str
    title: str
    items: tuple[Item, ...]


class Resume(ClosedModel):
    title: str | None
    profile: Profile
    sections: tuple[Section, ...]


def _matches(tags: frozenset[Tag], wanted: frozenset[Tag] | None) -> bool:
    return wanted is None or not tags or bool(tags & wanted)


def _pick[T: Item | Highlight](
    pool: Iterable[T], ids: Iterable[str], where: str
) -> list[T]:
    by_id = {x.id: x for x in pool}
    if missing := [i for i in ids if i not in by_id]:
        raise DataError(f"{where}: unknown ids {missing}")
    return [by_id[i] for i in ids]


def _narrow(item: Item, spec: SectionSpec) -> Item:
    if not isinstance(item, Highlighted):
        return item
    if (ids := spec.highlights.get(item.id)) is not None:
        chosen = _pick(item.highlights, ids, f"{spec.name}.{item.id}.highlights")
    else:
        chosen = [h for h in item.highlights if _matches(h.tags, spec.tags)]
    return item.model_copy(update={"highlights": tuple(chosen)})


def _section(library: Library, spec: SectionSpec) -> Section:
    if (kind := SECTIONS.get(spec.name)) is None:
        raise DataError(f"unknown section {spec.name!r}; known: {sorted(SECTIONS)}")
    pool = library.sections[spec.name]
    if unknown := set(spec.highlights) - {item.id for item in pool}:
        raise DataError(f"{spec.name}.highlights: unknown items {sorted(unknown)}")

    items = list(pool) if spec.include is None else _pick(pool, spec.include, spec.name)
    items = [_narrow(item, spec) for item in items if _matches(item.tags, spec.tags)]
    return Section(name=spec.name, title=spec.title or kind.title, items=tuple(items))


def resolve(library: Library, manifest: Manifest) -> Resume:
    return Resume(
        title=manifest.title,
        profile=library.profile,
        sections=tuple(_section(library, spec) for spec in manifest.sections),
    )
