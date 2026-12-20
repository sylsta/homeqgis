#!/usr/bin/env python3
"""Copy CHANGELOG.md into the changelog of homeQGIS/metadata.txt.

plugins.qgis.org shows the ``changelog`` key of metadata.txt; CHANGELOG.md is where
changes are written (Keep a Changelog: ``## [X.Y.Z] - date`` then ``- line`` items).
Each released version becomes one line of metadata.txt::

    changelog=
        0.4.0 - first change; second change
        0.3.1 - ...

The [Unreleased] section is left out. With ``--check``, nothing is written: the
script fails (exit 1) when metadata.txt is not what it would write, or when the
version of metadata.txt is a release (X.Y.Z) that CHANGELOG.md does not have.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = ROOT / "CHANGELOG.md"
METADATA = ROOT / "homeQGIS" / "metadata.txt"
HEADING = re.compile(r"^## \[([^\]]+)\]")


def versions():
    """[(version, [items])] of the released versions, newest first."""
    found, current = [], None
    for line in CHANGELOG.read_text(encoding="utf-8").splitlines():
        heading = HEADING.match(line)
        if heading:
            name = heading.group(1)
            current = None if name.lower() == "unreleased" else (name, [])
            if current:
                found.append(current)
        elif current and line.startswith("- "):
            current[1].append(line[2:].strip())
        elif current and line.startswith("  ") and current[1]:   # a wrapped item
            current[1][-1] += " " + line.strip()
    return found


def changelog_block():
    lines = ["changelog="]
    for version, items in versions():
        lines.append(f"    {version} - " + "; ".join(item.rstrip(".") for item in items))
    return lines


def replaced(metadata):
    """metadata.txt with its changelog block replaced (the block: the changelog= line
    and the indented lines after it)."""
    lines, out, skipping = metadata.splitlines(), [], False
    for line in lines:
        if line.startswith("changelog="):
            out.extend(changelog_block())
            skipping = True
            continue
        if skipping and (line.startswith((" ", "\t")) or not line.strip()):
            continue
        skipping = False
        out.append(line)
    if not any(line.startswith("changelog=") for line in lines):
        out.extend(changelog_block())
    return "\n".join(out) + "\n"


def main():
    metadata = METADATA.read_text(encoding="utf-8")
    wanted = replaced(metadata)
    if "--check" not in sys.argv:
        METADATA.write_text(wanted, encoding="utf-8")
        print(f"{METADATA.relative_to(ROOT)}: changelog of {len(versions())} versions")
        return 0
    ok = True
    if wanted != metadata:
        print("metadata.txt: its changelog is not CHANGELOG.md's: run make changelog")
        ok = False
    version = re.search(r"^version=(.*)$", metadata, re.M)
    version = version.group(1).strip() if version else ""
    if re.fullmatch(r"\d+\.\d+\.\d+", version) and version not in dict(versions()):
        print(f"CHANGELOG.md: no section for version {version}")
        ok = False
    if ok:
        print("CHANGELOG.md and metadata.txt agree")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
