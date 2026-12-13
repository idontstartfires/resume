"""Locate the project directories used by the app."""

from pathlib import Path


def project_root() -> Path:
    """Find the checkout when launched from its root or ``app/``."""
    cwd = Path.cwd().resolve()
    for candidate in (cwd, cwd.parent):
        if (candidate / "app" / "__init__.py").is_file() and (
            candidate / "content"
        ).is_dir():
            return candidate
    raise RuntimeError(f"Project root not found from {cwd}; run from the root or app/")
