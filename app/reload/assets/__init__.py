"""Browser reload script, mounted at ``/reload/assets``."""

from app.static import serve

__register__ = serve(__file__, path="/reload/assets", name="reload-assets")
