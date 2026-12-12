"""Assemble paper/geo_cnn_paper.md from its text source and the generated tables.

    python paper/assemble_geo_cnn.py [--check]
    python paper/assemble_geo_cnn.py --source paper/geo_cnn_short.src.md \
        --out paper/geo_cnn_short.md [--check]

The text source (`geo_cnn_paper.src.md`) holds the prose and one `@@KEY@@`
marker per generated table.  Every marker is replaced by the table with that
key from `docs/results/geo_pub_1/tables.md` (keys G*, F*, P*, D*, R*) or
`docs/results/geo_pub_2/tables.md` (keys H*), rows copied verbatim.  A marker
`@@KEY:1,2,5@@` keeps only the listed columns (counted from 1) of every row,
for narrow layouts; the cells themselves are still copied verbatim.  No number
is typed into a table by hand.  `--check` fails if the committed manuscript
differs from a fresh assembly.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCES = (ROOT / "docs/results/geo_pub_1/tables.md", ROOT / "docs/results/geo_pub_2/tables.md")
SOURCE = HERE / "geo_cnn_paper.src.md"
TITLE = re.compile(r"^\*\*Table ([A-Za-z0-9-]+)\. ")
MARKER = re.compile(r"^@@([A-Za-z0-9-]+)(?::([0-9,]+))?@@$")


def blocks(path: Path) -> dict[str, str]:
    found: dict[str, list[str]] = {}
    key = None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = TITLE.match(line)
        if match:
            key = match.group(1)
            if key in found:
                raise SystemExit(f"duplicate table key {key} in {path}")
            found[key] = []
        elif key is not None and line.startswith("|"):
            found[key].append(line)
    return {name: "\n".join(rows) for name, rows in found.items() if rows}


def select(block: str, columns: list[int]) -> str:
    """The listed columns (1-based) of every row of a pipe table, cells untouched."""
    rows = []
    for line in block.splitlines():
        cells = line.strip().strip("|").split("|")
        if max(columns) > len(cells):
            raise SystemExit(f"column {max(columns)} does not exist in: {line[:60]}")
        rows.append("|" + "|".join(cells[c - 1] for c in columns) + "|")
    return "\n".join(rows)


def assemble(source: Path = SOURCE, sources=SOURCES) -> str:
    tables: dict[str, str] = {}
    for path in sources:
        for key, block in blocks(path).items():
            if key in tables:
                raise SystemExit(f"table key {key} appears in two sources")
            tables[key] = block
    out, used = [], set()
    for line in source.read_text(encoding="utf-8").splitlines():
        match = MARKER.match(line.strip())
        if match:
            key, columns = match.group(1), match.group(2)
            if key not in tables:
                raise SystemExit(f"no generated table with key {key}")
            if match.group(0) in used:
                raise SystemExit(f"table {key} is used twice")
            used.add(match.group(0))
            block = tables[key]
            if columns:
                block = select(block, [int(c) for c in columns.split(",")])
            out.append(block)
        else:
            if "@@" in line:
                raise SystemExit(f"unresolved marker in: {line[:80]}")
            out.append(line)
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--source", type=Path, default=SOURCE, help="text source with @@KEY@@ markers")
    parser.add_argument("--out", type=Path, default=HERE / "geo_cnn_paper.md", help="assembled manuscript")
    args = parser.parse_args()
    text = assemble(args.source)
    target = args.out
    if args.check:
        if not target.exists() or target.read_text(encoding="utf-8") != text:
            sys.exit(f"{target.name} is not the assembly of {args.source.name} and the generated tables")
        print(f"{target.name} matches its source and the generated tables")
        return
    target.write_text(text, encoding="utf-8")
    print(f"wrote {target} ({len(text.split())} words)")


if __name__ == "__main__":
    main()
