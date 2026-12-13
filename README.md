# Resume

My resume as code. The content is written once as structured YAML, and each
tailored resume is a short layout that chooses from it. A small FastAPI app
renders the result to HTML that prints cleanly to PDF.

## Content and layouts

Hand-edited copies of a resume drift apart. Here, every job, bullet and skill
lives in a single content library, and a resume for a backend role is just a
layout file:

```yaml
title: Backend
sections:
  - experience:
      tags: [backend, distributed]
  - skills:
      include: [backend, languages, infra]
  - education
```

A layout selects content by tag or picks it by id, and it controls the order.
Untagged content counts as general and appears in every layout. Changing a
bullet once changes it in every resume that uses it.

## Design variants

The app has a control bar for trying out design decisions on the real page.
Each round of design work is a CSS file plus a small spec of axes, each with
mutually exclusive options. The chosen options are set as `data-*` attributes
on `<html>`, so options from different axes combine. They are also kept in the
query string, so any combination can be linked, compared and printed.

## Review

The rendered PDF also gets a cold read from a Claude agent
(`.claude/agents/resume-auditor.md`). The agent plays a recruiter, a hiring
manager or an engineer and sees only the PDF.

## Running

```sh
uv sync
uv run uvicorn app:serve --factory --reload   # http://localhost:8000
uv run python -m app.resume backend           # validate and print an outline
```

## Rebuilding PDFs

After `uv sync`, install Playwright's Chromium once.

```sh
uv run playwright install --only-shell chromium
```

Select **Print preview** in the web app to see the paginated PDF with the current
design settings. **Open PDF** opens that preview in its own tab.

These commands rebuild all layouts into `build/` or export a single layout.

```sh
uv run python -m app.resume --pdf --all
uv run python -m app.resume backend --pdf
```

The command uses the current content and core print styles. It replaces the PDF
named after each exported layout. Use `--output-dir PATH` to write to another
directory.

## Live reload

While serving, the app watches `app/` and `content/` for non-Python changes and
reloads open resume pages through server-sent events. Uvicorn's default `--reload`
filter handles Python changes; the page reloads when its event stream reconnects
after Uvicorn restarts the app. If you customize Uvicorn's reload includes, keep
them disjoint from the app's non-Python watcher.
