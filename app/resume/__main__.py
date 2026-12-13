"""Validate, inspect, or export a resume layout."""

import argparse
import sys
from pathlib import Path

from . import LAYOUTS_DIR, ROOT, DataError, build
from .models import Highlighted, SkillGroup
from .pdf import ExportError, export


def print_outline(name: str) -> None:
    resume = build(name)
    print(f"{resume.profile.name} - {resume.title or name}")
    for section in resume.sections:
        print(f"\n## {section.title}")
        for item in section.items:
            print(f"  {item.id}")
            if isinstance(item, Highlighted):
                for category, highlights in item.highlight_groups:
                    if category:
                        print(f"    {category}")
                    for h in highlights:
                        print(f"    - {h.id}")
            elif isinstance(item, SkillGroup):
                print(f"    {', '.join(item.skills)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.resume", description=__doc__)
    layouts = parser.add_mutually_exclusive_group()
    layouts.add_argument("layout", nargs="?", help="layout name (default: default)")
    layouts.add_argument("--all", action="store_true", help="export every layout")
    parser.add_argument("--pdf", action="store_true", help="export a PDF")
    parser.add_argument(
        "--output-dir", type=Path, help="PDF destination directory (default: build/)"
    )
    args = parser.parse_args(argv)
    if not args.pdf and (args.all or args.output_dir is not None):
        parser.error("--all and --output-dir require --pdf")

    name = args.layout or "default"
    try:
        if args.pdf:
            for path in export_pdfs(name, args.all, args.output_dir or ROOT / "build"):
                print(path)
        else:
            print_outline(name)
    except (DataError, ExportError, OSError) as e:
        print(e, file=sys.stderr)
        return 1
    return 0


def export_pdfs(name: str, all_layouts: bool, output_dir: Path) -> list[Path]:
    layouts = sorted(path.stem for path in LAYOUTS_DIR.glob("*.yaml") if path.is_file())
    if not layouts:
        raise DataError(f"{LAYOUTS_DIR}: no resume layouts found")
    if not all_layouts and name not in layouts:
        raise DataError(
            f"unknown resume layout {name!r} (available: {', '.join(layouts)})"
        )

    try:
        return export(layouts if all_layouts else [name], output_dir)
    except ModuleNotFoundError as e:
        if e.name not in {"httpx2", "playwright"}:
            raise
        raise ExportError(
            "PDF export requires the development dependencies. Run `uv sync`."
        ) from e


if __name__ == "__main__":
    sys.exit(main())
