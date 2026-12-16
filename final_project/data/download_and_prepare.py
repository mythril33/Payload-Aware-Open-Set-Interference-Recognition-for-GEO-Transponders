#!/usr/bin/env python3
"""Regenerate or verify the data used by the EE581 package (no download, no torch).

Two subcommands:

  geo-pub   Regenerate the simulated GEO-PUB/1 or GEO-PUB/2 observations
            OUTSIDE the repository with the repository's own frozen stage
            (``python -m research.geo_pub.run generate``), then verify every
            produced artifact against the committed data manifest
            (``data_manifest_geo_pub_1.json`` / ``data_manifest_geo_pub_2.json``
            next to this script). ``--verify-only`` skips generation.

  fiot      Verify a user-supplied copy of the Fraunhofer FIOT archive
            (``GNSS_dataset/data_FIOT/data.7z``) and, optionally, the publisher
            split lists by SHA-256 and size. Nothing is downloaded and nothing
            is redistributed: the licence statements of the source conflict
            (see ``DATA_CARD.md`` and ``paper/DATASET_LICENSE_REVIEW.md``).

``--dry-run`` prints what would run and exits 0. This script imports only the
standard library. Exit codes: 0 verified, 1 hash/size mismatch, 2 usage error
or missing input.

Examples::

  python final_project/data/download_and_prepare.py geo-pub --protocol geo-pub-1 --out /tmp/geo-pub --dry-run
  python final_project/data/download_and_prepare.py geo-pub --protocol geo-pub-2 --out ~/geo-pub2
  python final_project/data/download_and_prepare.py geo-pub --protocol geo-pub-1 --out ~/geo-pub --verify-only
  python final_project/data/download_and_prepare.py fiot --archive ~/fiot/data.7z
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGE_ROOT = HERE.parent                       # final_project/
REPO_ROOT_CANDIDATE = Path(__file__).resolve().parents[2]

MANIFESTS = {
    "geo-pub-1": HERE / "data_manifest_geo_pub_1.json",
    "geo-pub-2": HERE / "data_manifest_geo_pub_2.json",
}
# ``--config`` of research/geo_pub/run.py; GEO-PUB/1 is the runner's default.
CONFIG_ARGS = {
    "geo-pub-1": [],
    "geo-pub-2": ["--config", "configs/geo_pub2.json"],
}
# The runner writes <out>/data/<stem>.npz, <stem>.meta.jsonl and manifest.json
# (research/geo_pub/run.py:259, research/geo_pub/data.py:71,87).
DATA_SUBDIR = "data"

# Fraunhofer FIOT release. Values copied from the repository records:
#   research/public_data/README.md:60-61 (archive SHA-256 and size),
#   research/public_data/FIOT_CNN_PROTOCOL.md:17-22 (pinned revision, URLs),
#   docs/results/fiot_cnn2_2026-12-08.freeze.json:3-7 (revision, split hashes),
#   paper/DATASET_LICENSE_REVIEW.md:8-11 (licence status).
FIOT = {
    "zenodo_doi": "10.5281/zenodo.21333335",
    "zenodo_url": "https://zenodo.org/records/21333335",
    "publisher_repository": "FelixOtt94/FIOT_LC_laboratory",
    "publisher_revision": "2ae2c4d092db5a86de3ecdc058d8c3f2cbf97c26",
    "archive_path_in_repository": "GNSS_dataset/data_FIOT/data.7z",
    "archive_sha256": "f1a062ccfffdd4e0da31ed92af2f8c1c4386090170c3fa6644fee5caa3ffa2d8",
    "archive_size_bytes": 364187305,
    "split_sha256": {
        "train_FIOT.txt": "d295bababaa6938626be0fd43bc190479b6aec6d730ea4bb7cf3ec94cbb663b5",
        "test_FIOT.txt": "7fa00209df88ec5bcf42c08f22e5f26dfe02f727be75375f7121360a65a51155",
    },
}
FIOT_LICENCE_CAVEAT = (
    "Licence status: BLOCKED (unresolved at source). Every structured Zenodo field states\n"
    "CC BY-SA 4.0; the only free-text licence statement, repeated in the Zenodo description\n"
    "and in the upstream README, states CC BY-NC-SA 4.0. No licence file, second record\n"
    "version or publisher policy breaks the tie (paper/DATASET_LICENSE_REVIEW.md:8-11).\n"
    "The project follows the stricter reading (CC BY-NC-SA 4.0): local non-commercial\n"
    "research only. This script never downloads the archive and the package redistributes\n"
    "no image, split list, derived image, per-recording table or FIOT-trained weight."
)


def sha256_of(path: Path, chunk: int = 1 << 20) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(chunk), b""):
            digest.update(block)
    return digest.hexdigest()


def short(digest: str | None, n: int = 16) -> str:
    return "-" if digest is None else digest[:n]


def print_table(rows: list[list[str]], header: list[str]) -> None:
    widths = [max(len(str(r[i])) for r in [header] + rows) for i in range(len(header))]
    line = "  ".join(str(h).ljust(w) for h, w in zip(header, widths))
    print(line)
    print("  ".join("-" * w for w in widths))
    for r in rows:
        print("  ".join(str(c).ljust(w) for c, w in zip(r, widths)))


def repo_root() -> Path | None:
    """Repository checkout that holds the frozen generator, or None (extracted bundle)."""
    root = REPO_ROOT_CANDIDATE
    needed = (root / ".git", root / "research" / "geo_pub" / "run.py", root / "src" / "geosim")
    return root if all(p.exists() for p in needed) else None


def explain_no_repo() -> None:
    print("Generation needs the repository checkout, which was not found at", file=sys.stderr)
    print(f"  {REPO_ROOT_CANDIDATE}", file=sys.stderr)
    print("(expected a .git directory, research/geo_pub/run.py and src/geosim there).", file=sys.stderr)
    print("The GEO-PUB observations are produced by the repository's frozen simulator", file=sys.stderr)
    print("(src/geosim, hashes in the committed data manifest) through the staged runner", file=sys.stderr)
    print("research/geo_pub/run.py; its later fit/freeze/test stages need torch. Neither the", file=sys.stderr)
    print("simulator nor the runner is executed from the extracted bundle. Clone the repository,", file=sys.stderr)
    print("install its environment (final_project/environment.yml) and run from the repository", file=sys.stderr)
    print("root:", file=sys.stderr)
    print("  python -m research.geo_pub.run generate --out <dir outside the repository>", file=sys.stderr)
    print("  python -m research.geo_pub.run generate --config configs/geo_pub2.json --out <dir>", file=sys.stderr)
    print("then verify with: download_and_prepare.py geo-pub --protocol ... --out <dir> --verify-only", file=sys.stderr)


def load_manifest(protocol: str) -> dict:
    path = MANIFESTS[protocol]
    if not path.exists():
        raise SystemExit(f"committed data manifest missing: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def verify_geo_pub(protocol: str, out: Path) -> int:
    manifest = load_manifest(protocol)
    data_dir = out / DATA_SUBDIR
    rows: list[list[str]] = []
    n_ok = n_bad = n_missing = 0
    for stem, entry in manifest["artifacts"].items():
        for name, expected in entry["sha256"].items():
            path = data_dir / name
            if not path.exists():
                status, actual, size = "MISSING", None, "-"
                n_missing += 1
            else:
                actual = sha256_of(path)
                size = str(path.stat().st_size)
                if actual == expected:
                    status = "OK"
                    n_ok += 1
                else:
                    status = "MISMATCH"
                    n_bad += 1
            rows.append([stem, name, short(expected), short(actual), size, status])
    print(f"Protocol {manifest['protocol']}: verifying {data_dir} against {MANIFESTS[protocol].name}")
    print_table(rows, ["artifact", "file", "expected sha256", "actual sha256", "bytes", "status"])
    print(f"files: {n_ok} OK, {n_bad} MISMATCH, {n_missing} MISSING "
          f"(artifacts in manifest: {len(manifest['artifacts'])})")

    produced = data_dir / "manifest.json"
    if produced.exists():
        got = json.loads(produced.read_text(encoding="utf-8"))
        gen_diff = sorted(k for k in set(got.get("generator_sha256", {})) | set(manifest["generator_sha256"])
                          if got.get("generator_sha256", {}).get(k) != manifest["generator_sha256"].get(k))
        if gen_diff:
            print(f"generator_sha256 differs from the committed manifest for {len(gen_diff)} file(s): "
                  + ", ".join(gen_diff))
            print("  (the simulator source that produced the data is not the frozen one)")
        else:
            print("generator_sha256: identical to the committed manifest (same frozen simulator source)")
        for stem, entry in manifest["artifacts"].items():
            mine = got.get("artifacts", {}).get(stem)
            if mine is None:
                continue
            if mine.get("request") != entry["request"]:
                print(f"request differs for {stem}: produced {mine.get('request')} vs committed {entry['request']}")
            for key in ("n_samples", "n_groups", "per_family"):
                if mine.get(key) != entry.get(key):
                    print(f"{key} differs for {stem}: produced {mine.get(key)} vs committed {entry.get(key)}")
    else:
        print(f"note: {produced} not found; only file hashes were compared")

    if n_missing:
        return 2
    return 1 if n_bad else 0


def cmd_geo_pub(args: argparse.Namespace) -> int:
    out = Path(args.out).expanduser().resolve()
    root = repo_root()
    if root is not None and (out == root or root in out.parents):
        print(f"--out must be outside the repository ({root}); the runner refuses it "
              "(research/geo_pub/run.py:250-251).", file=sys.stderr)
        return 2
    if out == PACKAGE_ROOT or PACKAGE_ROOT in out.parents:
        print(f"--out must be outside the package tree ({PACKAGE_ROOT}).", file=sys.stderr)
        return 2

    python = args.python or sys.executable
    command = [python, "-m", "research.geo_pub.run", "generate", "--out", str(out)] + CONFIG_ARGS[args.protocol]
    if args.workers is not None:
        command += ["--workers", str(args.workers)]
    env = dict(os.environ)
    env.setdefault("OMP_NUM_THREADS", "2")
    env.setdefault("OPENBLAS_NUM_THREADS", "2")
    env.setdefault("MKL_NUM_THREADS", "2")
    env.setdefault("PYTHONHASHSEED", "0")

    manifest = load_manifest(args.protocol)
    if args.dry_run:
        print(f"[dry-run] protocol: {manifest['protocol']} (manifest {MANIFESTS[args.protocol].name})")
        if args.verify_only:
            print("[dry-run] generation skipped (--verify-only)")
        else:
            print(f"[dry-run] cwd: {root if root else REPO_ROOT_CANDIDATE}"
                  + ("" if root else "   <- repository checkout NOT found; generation would be refused"))
            print("[dry-run] command: " + " ".join(command))
            print("[dry-run] env: " + " ".join(f"{k}={env[k]}" for k in
                                            ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "PYTHONHASHSEED")))
        print(f"[dry-run] would verify {sum(len(e['sha256']) for e in manifest['artifacts'].values())} files "
              f"under {out / DATA_SUBDIR}:")
        for stem, entry in manifest["artifacts"].items():
            for name, expected in entry["sha256"].items():
                print(f"[dry-run]   {name:36s} {expected}")
        return 0

    if not args.verify_only:
        if root is None:
            explain_no_repo()
            return 2
        print("running from repository root:", root)
        print("command:", " ".join(command))
        result = subprocess.run(command, cwd=root, env=env)
        if result.returncode != 0:
            print(f"generation failed with exit code {result.returncode}", file=sys.stderr)
            return 2
    return verify_geo_pub(args.protocol, out)


def cmd_fiot(args: argparse.Namespace) -> int:
    print("Fraunhofer FIOT laboratory release (measured GNSS spectrogram images; not GEO data)")
    print(f"  Zenodo record : {FIOT['zenodo_doi']}  {FIOT['zenodo_url']}")
    print(f"  publisher     : {FIOT['publisher_repository']} @ {FIOT['publisher_revision']}")
    print(f"  archive       : {FIOT['archive_path_in_repository']} "
          f"({FIOT['archive_size_bytes']:,} bytes, SHA-256 {FIOT['archive_sha256']})")
    print("  The Zenodo ZIP holds the repository snapshot and Git-LFS pointers, not the binary data;")
    print("  the archive is a Git-LFS object of the publisher repository (paper/DATASET_LICENSE_REVIEW.md:22,24).")
    print("  This script does not download anything. Obtain the files from the publisher yourself.")
    print(FIOT_LICENCE_CAVEAT)

    checks: list[tuple[str, Path | None, str, int | None]] = [
        ("data.7z", Path(args.archive).expanduser() if args.archive else None,
         FIOT["archive_sha256"], FIOT["archive_size_bytes"]),
        ("train_FIOT.txt", Path(args.train_list).expanduser() if args.train_list else None,
         FIOT["split_sha256"]["train_FIOT.txt"], None),
        ("test_FIOT.txt", Path(args.test_list).expanduser() if args.test_list else None,
         FIOT["split_sha256"]["test_FIOT.txt"], None),
    ]
    if args.dry_run:
        print("[dry-run] would verify:")
        for label, path, expected, size in checks:
            where = str(path) if path else "(not given)"
            print(f"[dry-run]   {label:16s} {where}  expected sha256 {expected}"
                  + (f", size {size:,} B" if size else ""))
        return 0
    if args.archive is None and args.train_list is None and args.test_list is None:
        print("nothing to verify: give --archive PATH (and optionally --train-list/--test-list)", file=sys.stderr)
        return 2

    rows: list[list[str]] = []
    worst = 0
    for label, path, expected, size in checks:
        if path is None:
            continue
        if not path.exists():
            rows.append([label, str(path), "-", short(expected), "-", "MISSING"])
            worst = max(worst, 2)
            continue
        actual_size = path.stat().st_size
        size_ok = size is None or actual_size == size
        actual = sha256_of(path)
        ok = size_ok and actual == expected
        status = "OK" if ok else ("SIZE MISMATCH" if not size_ok else "SHA256 MISMATCH")
        rows.append([label, str(path), f"{actual_size:,}", short(expected), short(actual), status])
        if not ok:
            worst = max(worst, 1)
    print_table(rows, ["file", "path", "bytes", "expected sha256", "actual sha256", "status"])
    if worst == 0:
        print("verified: the supplied file(s) match the hashes recorded in the repository")
    elif worst == 1:
        print("MISMATCH: the supplied file is not the pinned publisher file; do not use it for FIOT-CNN/2")
    return worst


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="download_and_prepare.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    g = sub.add_parser("geo-pub", help="regenerate (outside the repository) and verify the simulated GEO-PUB data")
    g.add_argument("--protocol", choices=sorted(MANIFESTS), required=True)
    g.add_argument("--out", required=True, help="output directory OUTSIDE the repository; data goes to <out>/data")
    g.add_argument("--workers", type=int, default=None, help="passed to research.geo_pub.run (its default is 4)")
    g.add_argument("--python", default=None, help="interpreter for the generate stage (default: this one)")
    g.add_argument("--verify-only", action="store_true", help="skip generation; only verify <out>/data")
    g.add_argument("--dry-run", action="store_true", help="print the command and the files to verify; run nothing")
    g.set_defaults(func=cmd_geo_pub)

    f = sub.add_parser("fiot", help="verify a user-supplied FIOT archive by SHA-256 and size; never downloads")
    f.add_argument("--archive", default=None, help="local path of GNSS_dataset/data_FIOT/data.7z")
    f.add_argument("--train-list", default=None, help="local path of GNSS_dataset/train_FIOT.txt (optional)")
    f.add_argument("--test-list", default=None, help="local path of GNSS_dataset/test_FIOT.txt (optional)")
    f.add_argument("--dry-run", action="store_true", help="print what would be verified; read nothing")
    f.set_defaults(func=cmd_fiot)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
