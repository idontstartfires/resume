"""Snapshot a layout from the repository root."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("number", type=int)
parser.add_argument("layout", nargs="?", default="default")
args = parser.parse_args()
if args.number < 1 or not re.fullmatch(r"[\w-]+", args.layout):
    parser.error("Use a positive number and layout name")
dest = Path(f"docs/audits/rounds/{args.number:03}")
if dest.exists():
    parser.error(f"{dest} already exists")
sp.run(["git", "check-ignore", "-q", str(dest / "resume.pdf")], check=True)
revision = sp.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
dirty = bool(sp.check_output(["git", "status", "--porcelain"]))
with tempfile.TemporaryDirectory() as tmp:
    sp.run([sys.executable, "-m", "app.resume", args.layout, "--pdf",
            "--output-dir", tmp], check=True)
    pdf = (Path(tmp) / f"{args.layout}.pdf").read_bytes()
    if not pdf.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF")
dest.mkdir(parents=True)
(dest / "context").mkdir()
(dest / "resume.pdf").write_bytes(pdf)
(dest / "manifest.yaml").write_text(json.dumps(dict(
    layout=args.layout, revision=revision, dirty=dirty,
    sha256=hashlib.sha256(pdf).hexdigest()), indent=2) + "\n")
print(dest)
