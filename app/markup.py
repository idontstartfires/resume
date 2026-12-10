"""Inline Markdown for content text."""

from markdown_it import MarkdownIt
from markupsafe import Markup

_MD = MarkdownIt("commonmark", {"html": False, "typographer": True}).enable(
    ["replacements", "smartquotes"]
)


def inline(text: str) -> Markup:
    """Render inline Markdown."""
    return Markup(_MD.renderInline(text))
