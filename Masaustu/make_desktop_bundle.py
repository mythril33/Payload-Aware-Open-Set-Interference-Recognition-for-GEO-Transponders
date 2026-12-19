#!/usr/bin/env python3
"""Build the desktop bundle ``dist/GEO_Final_Project_Masaustu.zip`` (stdlib only, deterministic).

    python Masaustu/make_desktop_bundle.py            build the zip, print member count, size and sha256
    python Masaustu/make_desktop_bundle.py --dry-run  list the members and the count; write nothing
    python Masaustu/make_desktop_bundle.py --out P    write the zip to P instead of dist/ (directories created)

Bundle layout (one top folder, so the launchers find ``./final_project`` next to themselves)::

    GEO_Final_Project_Masaustu/
        final_project/**        every file of <repo>/final_project as it is on disk, except
                                __pycache__/, .venv_demo/ and demo/out_figures/
        KUR.bat kur.sh          DEMO_CALISTIR.bat demo_calistir.sh      SEKILLER.bat sekiller.sh
        PANO.bat pano.sh        SIMULATOR.bat simulator.sh
        README.md KULLANIM.md   (copies of the files in Masaustu/)
        BASLA.txt               Turkish seven-line quick start (generated here)

Determinism: members are sorted by archive name; every ZipInfo carries the fixed timestamp
2026-12-16 00:00:00, ZIP_DEFLATED at a fixed compression level and a Unix external_attr of
0o755 for files that are executable on disk (the .sh launchers) and 0o644 otherwise. Two builds
from identical trees give byte-identical archives (same zlib). The ``dist/`` directory is
git-ignored; the archive is never committed. Nothing is downloaded; torch is never imported.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent              # <repo>/Masaustu
REPO = HERE.parent
FINAL_PROJECT = REPO / "final_project"
TOP = "GEO_Final_Project_Masaustu"
DEFAULT_OUT = REPO / "dist" / f"{TOP}.zip"
FIXED_TIME = (2026, 12, 16, 0, 0, 0)
COMPRESSLEVEL = 9

LAUNCHERS = ("KUR.bat", "kur.sh", "DEMO_CALISTIR.bat", "demo_calistir.sh", "SEKILLER.bat", "sekiller.sh",
             "PANO.bat", "pano.sh", "SIMULATOR.bat", "simulator.sh")
DOCS = ("README.md", "KULLANIM.md")
SKIP_DIR_NAMES = {"__pycache__", ".venv_demo"}
SKIP_RELATIVE_DIRS = {("demo", "out_figures")}

# Turkish quick start (seven lines); UTF-8 with BOM so Windows Notepad shows the diacritics; CRLF for Notepad.
BASLA_TXT = "\ufeff" + "\r\n".join((
    "1. Python 3.12 veya daha yenisini python.org'dan kurun; kurulumda 'Add python.exe to PATH' kutusunu i\u015faretleyin.",
    "2. KUR.bat dosyas\u0131na bir kez \u00e7ift t\u0131klay\u0131n (internet gerekir; numpy, scipy, matplotlib ve streamlit kurulur).",
    "3. DEMO_CALISTIR.bat dosyas\u0131na \u00e7ift t\u0131klay\u0131n; pencerenin sonunda 'DEMO PASS sha256=' sat\u0131r\u0131 g\u00f6r\u00fcnmelidir.",
    "4. PANO.bat e\u011fitim panosunu taray\u0131c\u0131da a\u00e7ar (http://127.0.0.1:8501); kapatmak i\u00e7in pencerede Ctrl+C.",
    "5. SIMULATOR.bat kavram sim\u00fclat\u00f6r\u00fcn\u00fc taray\u0131c\u0131da a\u00e7ar (\u00e7evrimd\u0131\u015f\u0131 HTML; oyuncak veri, makale say\u0131s\u0131 \u00fcretmez).",
    "6. SEKILLER.bat \u015fekilleri final_project\\demo\\out_figures klas\u00f6r\u00fcne yeniden \u00fcretir.",
    "7. Makale: final_project\\paper\\paper.pdf; sonu\u00e7lar: final_project\\results; ayr\u0131nt\u0131l\u0131 anlat\u0131m: KULLANIM.md.",
)) + "\r\n"


def iter_final_project_files() -> list[Path]:
    """Every regular file under final_project/ as it is on disk, minus the skipped directories."""
    files: list[Path] = []
    for path in sorted(FINAL_PROJECT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(FINAL_PROJECT)
        parts = rel.parts[:-1]
        if any(part in SKIP_DIR_NAMES for part in parts):
            continue
        if any(parts[:len(skip)] == skip for skip in SKIP_RELATIVE_DIRS):
            continue
        files.append(path)
    return files


def collect_members() -> list[tuple[str, Path | bytes]]:
    """(archive name, source path or literal bytes), sorted by archive name."""
    missing = [name for name in LAUNCHERS + DOCS if not (HERE / name).is_file()]
    if not (FINAL_PROJECT / "demo" / "run_demo.py").is_file():
        missing.append(str(FINAL_PROJECT / "demo" / "run_demo.py"))
    if missing:
        sys.stderr.write("ERROR: missing bundle inputs: " + ", ".join(missing) + "\n")
        sys.exit(2)
    members: dict[str, Path | bytes] = {}
    for path in iter_final_project_files():
        arc = f"{TOP}/final_project/" + path.relative_to(FINAL_PROJECT).as_posix()
        members[arc] = path
    for name in LAUNCHERS + DOCS:
        members[f"{TOP}/{name}"] = HERE / name
    members[f"{TOP}/BASLA.txt"] = BASLA_TXT.encode("utf-8")
    for arc in members:
        if "\\" in arc or arc.startswith("/") or ".." in arc.split("/"):
            raise ValueError(f"unsafe archive name: {arc}")
    return sorted(members.items())


def zip_info(arc: str, executable: bool) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(arc, date_time=FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3                              # Unix, so external_attr carries the mode
    info.external_attr = (0o100755 if executable else 0o100644) << 16
    return info


def build(out: Path) -> tuple[int, int, str]:
    members = collect_members()
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=COMPRESSLEVEL) as zf:
        for arc, source in members:
            if isinstance(source, Path):
                data = source.read_bytes()
                executable = source.suffix == ".sh"   # by extension, so Windows and Linux builds agree
            else:
                data, executable = source, False
            zf.writestr(zip_info(arc, executable), data, compress_type=zipfile.ZIP_DEFLATED,
                        compresslevel=COMPRESSLEVEL)
    tmp.replace(out)
    data = out.read_bytes()
    return len(members), len(data), hashlib.sha256(data).hexdigest()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="list the members and their count, write nothing")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help=f"output path (default {DEFAULT_OUT})")
    args = parser.parse_args(argv)
    if args.dry_run:
        members = collect_members()
        for arc, _ in members:
            print(arc)
        print(f"members: {len(members)}")
        print(f"output (not written): {args.out}")
        return 0
    count, size, digest = build(args.out)
    print(f"members: {count}")
    print(f"written: {args.out}")
    print(f"size: {size} bytes")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
