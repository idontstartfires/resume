"""Control-bar styles and script, mounted at ``/variants``."""

from app.static import serve

__register__ = serve(__file__, path="/variants", name="variants")
