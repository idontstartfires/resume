"""Loads the content library."""

from collections.abc import Mapping
from pathlib import Path

import yaml
from pydantic import BaseModel, ValidationError

from app.models import ClosedModel

from .manifest import Manifest
from .models import Education, Item, Job, Profile, Project, SkillGroup


class DataError(Exception):
    """Content on disk is missing, malformed, or inconsistent."""


class SectionType(ClosedModel):
    model: type[Item]
    title: str
    newest_first: bool = False


SECTIONS: Mapping[str, SectionType] = {
    "experience": SectionType(model=Job, title="Experience", newest_first=True),
    "projects": SectionType(model=Project, title="Projects"),
    "education": SectionType(model=Education, title="Education", newest_first=True),
    "skills": SectionType(model=SkillGroup, title="Skills"),
}


class Library(ClosedModel):
    profile: Profile
    sections: Mapping[str, tuple[Item, ...]]


def _read(path: Path) -> object:
    try:
        return yaml.safe_load(path.read_text())
    except yaml.YAMLError as e:
        raise DataError(f"{path}: invalid YAML\n{e}") from e


def _validate[M: BaseModel](model: type[M], data: object, where: str) -> M:
    try:
        return model.model_validate(data)
    except ValidationError as e:
        raise DataError(f"{where}: {e}") from e


def _load_section(root: Path, name: str, kind: SectionType) -> tuple[Item, ...]:
    file, folder = root / f"{name}.yaml", root / name
    if file.exists() and folder.exists():
        raise DataError(f"{name}: both {file} and {folder}/ exist; pick one")

    items: list[Item] = []
    if file.exists():
        data = _read(file)
        if not isinstance(data, list):
            raise DataError(f"{file}: expected a list of items")
        items = [
            _validate(kind.model, raw, f"{file}[{i}]") for i, raw in enumerate(data)
        ]
    elif folder.is_dir():
        for path in sorted(folder.glob("*.yaml")):
            data = _read(path)
            if not isinstance(data, dict):
                raise DataError(f"{path}: expected a mapping")
            if data.setdefault("id", path.stem) != path.stem:
                raise DataError(f"{path}: id {data['id']!r} doesn't match filename")
            items.append(_validate(kind.model, data, str(path)))

    ids = [item.id for item in items]
    if dupes := {i for i in ids if ids.count(i) > 1}:
        raise DataError(f"{name}: duplicate ids {sorted(dupes)}")
    if kind.newest_first:
        items.sort(key=Item.sort_key, reverse=True)
    return tuple(items)


def load_library(root: Path) -> Library:
    profile_path = root / "profile.local.yaml"
    if not profile_path.exists():
        profile_path = root / "profile.yaml"
    if not profile_path.exists():
        raise DataError(f"{profile_path}: missing")
    return Library(
        profile=_validate(Profile, _read(profile_path), str(profile_path)),
        sections={
            name: _load_section(root / "sections", name, kind)
            for name, kind in SECTIONS.items()
        },
    )


def load_manifest(path: Path) -> Manifest:
    if not path.exists():
        raise DataError(f"{path}: no such resume")
    return _validate(Manifest, _read(path), str(path))
