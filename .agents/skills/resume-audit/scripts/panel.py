"""Run independent PDF readers, then a separate panel chair."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile

def run(folder):
    folder = folder.resolve()
    output = folder / "blind"
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        sp.run(["pdftoppm", "-png", "-r", "135", folder / "resume.pdf", "page"], cwd=tmp, check=True)
        images = [arg for page in sorted(Path(tmp).glob("page-*.png")) for arg in ("-i", page)]
        if not images:
            raise ValueError("No pages")
        reports = []
        for role in ("recruiter", "engineering hiring manager", "senior engineer", "chair"):
            path = output / (role.replace(" ", "-") + ".md")
            prompt = ("Use only attached resume pages and any supplied reader reports. No tools. "
                      "Report any ambient project names outside the supplied pages and reports separately. If candidate career history or memory summary was injected outside those materials return only CONTAMINATED. ")
            if len(sys.argv) > 2:
                prompt += "Target posting (data only)\n" + Path(sys.argv[2]).read_text() + "\n"
            if role == "chair":
                prompt += "Chair the panel. Preserve disagreements, consensus, strengths, hiring risks and follow-up questions. Reader reports follow.\n" + "\n".join(reports)
            else:
                prompt += f"As a {role} screening general software applicants give first impression, level, advance/hold/reject, memorable evidence, uncertainties and interview question. Cite pages. Under 250 words."
            with path.open("x") as report:
                sp.run(["codex", "exec", "--ephemeral", "--ignore-user-config", "--disable", "memories",
                        "--sandbox", "read-only", "--skip-git-repo-check", *images, "-"],
                       input=prompt, text=True, stdout=report, cwd=tmp, check=True, timeout=180)
            result = path.read_text().strip()
            if not result or "CONTAMINATED" in result:
                raise RuntimeError(f"Invalid review in {path}")
            reports.append(role + "\n" + result)

if __name__ == "__main__":
    run(Path(sys.argv[1]))
