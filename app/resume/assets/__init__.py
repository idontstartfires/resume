"""Static files for the resume page, mounted at ``/resume/assets``."""

from app.static import serve

__register__ = serve(__file__, path="/resume/assets", name="resume-assets")
