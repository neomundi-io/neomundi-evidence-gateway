#!/usr/bin/env python3
"""Regenerate a `manifest.json` {file, bytes, sha256} list.

This used to be a paragraph of prose in docs/demo/MAINTENANCE.md that told a
human to paste a heredoc. EVPUBSURF-AUDIT named this as a defect in its own
right: "the verification is an epreuve, the generation is prose" -- the one
asymmetry the badge-generation motif in neomundi-integrations already gets
right and this directory did not. This script closes that gap; it replaces
the prose recipe, never supplements it.

ONE BASE, MANY INCLUDES -- so the SAME tool reproduces two different
manifest scopes without becoming two tools:

  - docs/demo/data/manifest.json covers ONLY artifacts/ and data/, never the
    page itself (index.html) or its maintenance docs:

        python tools/generate_manifest.py --base docs/demo \\
            --include artifacts --include data \\
            --out docs/demo/data/manifest.json --generated-on 2026-12-04

  - docs/data/manifest.json covers everything under its own base, because
    there is no page there -- it IS the data:

        python tools/generate_manifest.py --base docs/data --include . \\
            --out docs/data/manifest.json --generated-on 2026-12-04

manifest.json is EXCLUDED from its own listing, always: a container does not
contain its own digest.

--generated-on is REQUIRED, never read from the clock -- see
generate_public_data.py for why: a script that stamped date.today() would
make two runs on the same input, on two different days, disagree.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


NOTE = (
    "SHA-256 of every file published from this directory. Class `document`: "
    "it establishes that the file you downloaded is the one published here. "
    "It establishes NO origin -- anyone holding the file computes the same "
    "digest. manifest.json is absent from its own list: a container does not "
    "contain its own digest."
)


def collect(base: Path, includes: list[str]) -> list[dict]:
    entries = []
    seen: set[str] = set()
    for include in includes:
        start = base if include == "." else base / include
        if not start.exists():
            continue
        for path in sorted(start.rglob("*") if start.is_dir() else [start]):
            if not path.is_file():
                continue
            rel = path.relative_to(base).as_posix()
            if rel == "manifest.json" or rel.endswith("/manifest.json"):
                continue
            if rel in seen:
                continue
            seen.add(rel)
            data = path.read_bytes()
            entries.append(
                {"file": rel, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            )
    return sorted(entries, key=lambda e: e["file"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", required=True, type=Path, help="paths in the manifest are relative to this")
    parser.add_argument(
        "--include", action="append", required=True,
        help="subdirectory under --base to hash, recursively; '.' means everything. Repeatable.",
    )
    parser.add_argument("--out", required=True, type=Path, help="manifest file to write")
    parser.add_argument("--generated-on", required=True)
    args = parser.parse_args()

    entries = collect(args.base, args.include)
    manifest = {"note": NOTE, "generated_on": args.generated_on, "files": entries}

    args.out.parent.mkdir(parents=True, exist_ok=True)
    # newline="\n": write_text() otherwise translates to CRLF on Windows,
    # silently -- see generate_public_data.py for the same trap paid once.
    args.out.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"[OK] {len(entries)} file(s) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
