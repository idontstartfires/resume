"""Validate content and print a resume's outline."""

import sys

from . import DataError, build
from .models import Highlighted, SkillGroup


def main(name: str = "default") -> int:
    try:
        resume = build(name)
    except DataError as e:
        print(e, file=sys.stderr)
        return 1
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
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
