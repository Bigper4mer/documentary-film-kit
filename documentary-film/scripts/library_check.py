"""Verify the shipped library and locate optional host skills without running them."""
import argparse
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "library"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    manifest = json.loads((LIBRARY / "files.json").read_text())
    bad = [name for name, expected in manifest.items()
           if not (LIBRARY / name).is_file() or digest(LIBRARY / name) != expected]
    if bad:
        raise SystemExit("Missing or changed library files: " + ", ".join(bad))
    for row in json.loads((LIBRARY / "specialists.json").read_text()):
        if not (LIBRARY / row["resource"]).exists():
            raise SystemExit("Missing stage resource for " + row["name"])
    return len(manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-root", action="append", type=Path, default=[])
    args = parser.parse_args()
    total = verify()
    casebook = ROOT / "casebook"
    if (casebook / "files.json").is_file():
        for name, expected in json.loads((casebook / "files.json").read_text()).items():
            asset = casebook / name
            if not asset.is_file() or digest(asset) != expected:
                raise SystemExit("Missing or changed private casebook file: " + name)
    codex = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    roots = [ROOT / "casebook/skills", codex / "skills", Path.home() / ".agents/skills",
             Path.cwd() / ".agents/skills", *args.skills_root]
    catalog = json.loads((LIBRARY / "specialists.json").read_text())
    host = {}
    for row in catalog:
        if row["delivery"] != "external":
            continue
        name = row["name"]
        matches = [base / name / "SKILL.md" for base in roots]
        matches.extend(codex.glob("plugins/cache/*/*/*/skills/" + name + "/SKILL.md"))
        path = next((candidate for candidate in matches if candidate.is_file()), None)
        status = "use stage fallback"
        if path:
            expected = row.get("local_entrypoint_sha256")
            status = "found" if not expected else (
                "recorded revision" if digest(path) == expected else "different revision")
        host[name] = {"status": status, "path": str(path) if path else None}
    print(json.dumps({"verified_files": total, "specialists": len(catalog), "host": host}, indent=2))


if __name__ == "__main__":
    main()
