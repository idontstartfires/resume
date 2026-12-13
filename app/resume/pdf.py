"""Print the app's resume pages with headless Chromium."""

import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote, urlsplit

from app import serve, variants

ORIGIN = "http://resume.test"


class ExportError(Exception):
    """The resume page could not be rendered or printed."""


async def render(layouts: list[str], query: str | None = None) -> dict[str, bytes]:
    try:
        from httpx2 import ASGITransport, AsyncClient
        from playwright.async_api import Error, Route, async_playwright
    except ImportError as e:
        raise ExportError(
            "PDF rendering requires the project's dev dependencies."
        ) from e

    app = serve()
    if query is None:
        app.dependency_overrides[variants.load_rounds] = lambda: ()
    suffix = f"?{query}" if query else ""
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    try:
        async with (
            AsyncClient(transport=transport) as client,
            async_playwright() as playwright,
        ):
            browser = await playwright.chromium.launch()
            try:
                page = await browser.new_page(java_script_enabled=False)
                await page.emulate_media(media="print")
                failures: list[str] = []

                async def serve_request(route: Route) -> None:
                    url = route.request.url
                    response = await client.get(url)
                    if not response.is_success:
                        failures.append(f"{urlsplit(url).path}: {response.text}")
                    await route.fulfill(
                        status=response.status_code,
                        content_type=response.headers.get("content-type"),
                        body=response.content,
                    )

                await page.route(f"{ORIGIN}/**", serve_request)
                pdfs = {}
                for layout in layouts:
                    await page.goto(f"{ORIGIN}/resume/{quote(layout, safe='')}{suffix}")
                    if failures:
                        raise ExportError("\n".join(failures))
                    pdfs[layout] = await page.pdf(
                        prefer_css_page_size=True, print_background=True, tagged=True
                    )
                return pdfs
            finally:
                await browser.close()
    except Error as e:
        raise ExportError(str(e)) from e


def export(layouts: list[str], output_dir: Path) -> list[Path]:
    """Render the batch before replacing any of the destination PDFs."""
    pdfs = asyncio.run(render(layouts))
    output_dir.mkdir(parents=True, exist_ok=True)
    files = [output_dir / f"{layout}.pdf" for layout in layouts]
    with TemporaryDirectory(dir=output_dir) as staging_dir:
        staging = Path(staging_dir)
        for layout, pdf in pdfs.items():
            (staging / f"{layout}.pdf").write_bytes(pdf)
        for path in files:
            (staging / path.name).replace(path)
    return files
