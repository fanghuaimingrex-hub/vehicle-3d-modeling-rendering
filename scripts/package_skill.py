"""Create the upload ZIP and portable instruction file from an explicit allowlist."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
FILES = ("SKILL.md", "references/hosts.md", "references/research.md", "references/contract.md",
         "references/review.md", "scripts/geometry.py", "scripts/vehicle.py", "assets/viewer.html")


def main():
    dest = ROOT / "dist"
    dest.mkdir(exist_ok=True)
    name = "vehicle-3d-modeling-rendering"
    archive = dest / (name + ".zip")
    portable = dest / (name + ".md")
    intro = """# Vehicle 3D Modeling Rendering

Author · weymy

Apply SKILL.md in the user's language. Begin with the 15-second walkaround gate.
Compare every render to the originals and ask before each refinement. Stop at five renders total.
Each heading names a file. Restore the contents inside the six-backtick fences as UTF-8 files,
preserving the paths below a new local folder. For limited hosts, follow references/hosts.md.

"""
    blocks = [intro]
    with ZipFile(archive, "w", ZIP_DEFLATED) as z:
        for item in FILES:
            content = (ROOT / item).read_text(encoding="utf-8")
            if "``````" in content:
                raise ValueError("Unexpected delimiter in " + item)
            z.writestr(item, content)
            blocks.append(f"## {item}\n\n``````\n{content}\n``````\n\n")
    portable.write_text("".join(blocks), encoding="utf-8")
    print(archive, portable, sep="\n")


if __name__ == "__main__":
    main()
