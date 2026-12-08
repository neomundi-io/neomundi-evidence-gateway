#!/usr/bin/env python3
"""Publish the current mapping's classifications without copying internal evidence."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import yaml


def public_locator(url):
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or parts.netloc not in {
        "data.europa.eu", "eur-lex.europa.eu",
    }:
        raise ValueError(f"Unexpected public legal text locator: {url}")
    return urlunsplit(parts._replace(scheme="https"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mapping", type=Path)
    parser.add_argument("referential", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    mapping = yaml.safe_load(args.mapping.read_text(encoding="utf-8"))
    referential = yaml.safe_load(args.referential.read_text(encoding="utf-8"))
    revision = referential["referential_content_revision"]
    if mapping["targets_referential"]["content_revision"] != revision:
        raise ValueError("The mapping and referential must describe the same revision")

    source = {r["id"]: r for r in referential["requirements"]}
    requirements = [
        {
            "requirement": row["requirement"],
            "coverage": row["coverage"],
            "legal_review": row["legal_review"]["status"],
            "source_url": public_locator(source[row["requirement"]]["source_text_url"]),
        }
        for row in mapping["entries"]
    ]
    output = {
        "revision": revision,
        "article_count": len({source[row["requirement"]]["article"] for row in requirements}),
        "requirements": requirements,
    }
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
