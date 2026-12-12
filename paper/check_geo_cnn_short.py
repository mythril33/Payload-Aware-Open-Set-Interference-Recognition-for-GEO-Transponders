"""Check a condensed manuscript against the audited full manuscript.

    python paper/check_geo_cnn_short.py [paper/geo_cnn_short.md]

Every number in `geo_cnn_short.md` that has a decimal point or at least three
digits must also occur in `geo_cnn_paper.md`, whose table rows are verified
against the committed score tables by `research.geo_pub.audit --paper`.  The
number cells of every table row must occur, in order, in one row of the
generated tables (`docs/results/geo_pub_{1,2}/tables.md`).  The check is
deliberately crude: it catches a mistyped value, not a value quoted in the wrong
sentence or under the wrong row label.  Citation keys must exist in the
bibliography.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
NUMBER = re.compile(r"(?<![\w.])[+\-]?\d+(?:\.\d+)?(?![\w]|\.\d)")
# Numbers that describe the condensed text itself and are absent from the full one.
OWN = {"0.031", "0.134"}  # written unsigned here, as +0.031 / +0.134 in the full text


def numbers(text: str) -> set[str]:
    text = text.replace("−", "-")
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)  # 1,265 -> 1265
    return {token.lstrip("+") for token in NUMBER.findall(text)}


def cells(line: str) -> list[str]:
    return [cell.strip().replace("\u2212", "-") for cell in line.strip().strip("|").split("|")]


def unmatched_rows(short: str, full: str) -> list[str]:
    """Table rows of the condensed text whose number cells match no generated row.

    A row copied verbatim from the full manuscript (its hand-typed tables) passes.
    """
    verbatim = set(line.strip() for line in full.splitlines() if line.startswith("|"))
    generated = []
    for name in ("geo_pub_1", "geo_pub_2"):
        table = HERE.parent / "docs" / "results" / name / "tables.md"
        generated += [cells(line) for line in table.read_text(encoding="utf-8").splitlines() if line.startswith("|")]
    bad = []
    for line in short.splitlines():
        if not line.startswith("|") or line.strip() in verbatim:
            continue
        values = [cell for cell in cells(line)[1:] if re.match(r"^[+\-]?\d", cell)]
        if not values:
            continue  # header or separator
        for row in generated:
            rest = iter(row)  # a cell matches with or without its interval: "0.784 (0.757-0.811)"
            if all(any(cell == value or cell.startswith(value + " ") for cell in rest) for value in values):
                break
        else:
            bad.append(line)
    return bad


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "geo_cnn_short.md"
    short = target.read_text(encoding="utf-8")
    full = (HERE / "geo_cnn_paper.md").read_text(encoding="utf-8")
    body = short.split("\n---\n", 1)[1] if short.startswith("---") else short
    reference = numbers(full) | {value.lstrip("-") for value in numbers(full)}
    prose = re.sub(r"^#.*$|Sections? [IVX\d]+(?:[.-][A-Z\d]+)?", "", short, flags=re.M)  # own section numbers
    wanted = {n for n in numbers(prose) if "." in n or len(n.lstrip("-")) >= 3}
    missing = sorted(n for n in wanted if n not in reference and n.lstrip("-") not in reference and n not in OWN)
    keys = set(re.findall(r"@([A-Za-z][A-Za-z0-9]+)", body))
    bib = set(re.findall(r"^@\w+\{([^,]+),", (HERE / "geo_cnn_references.bib").read_text(encoding="utf-8"), re.M))
    unknown = sorted(keys - bib)
    words = len(re.sub(r"^\|.*$", "", body, flags=re.M).split())
    print(f"numbers checked: {len(wanted)}; citation keys: {len(keys)}; words outside tables: {words}")
    rows = unmatched_rows(short, full)
    if missing or unknown or rows:
        sys.exit(f"not in the full manuscript: {missing}; unknown citation keys: {unknown}; unmatched table rows: {rows}")
    print("every checked number occurs in geo_cnn_paper.md; every table row matches a generated row; all citation keys resolve")


if __name__ == "__main__":
    main()
