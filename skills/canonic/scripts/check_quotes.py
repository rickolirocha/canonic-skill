#!/usr/bin/env python3
"""Verify literal contiguous excerpts in UTF-8 sources, not meaning or privacy.

Manifest JSON: [{"source":"relative/file.txt","excerpt":"exact words",
                 "start_line":1,"end_line":10}]
Line bounds are optional together; paths relative to manifest directory.
No normalization, fuzzy matches, source writes or external paths.
"""
import argparse
import json
from pathlib import Path


def verify(manifest):
    root = manifest.resolve().parent
    records = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(records, list) or not records:
        raise ValueError("manifest must contain a nonempty list")
    errors = []
    for i, record in enumerate(records, 1):
        try:
            path = Path(record["source"])
            excerpt = record["excerpt"]
            if path.is_absolute() or ".." in path.parts or not isinstance(excerpt, str) or not excerpt.strip():
                raise ValueError("invalid relative path or empty excerpt")
            source = root
            for part in path.parts:
                source = source / part
                if source.is_symlink():
                    raise ValueError("symlink source not supported")
            text = source.read_text(encoding="utf-8-sig")
            first, last = record.get("start_line"), record.get("end_line")
            if first is not None or last is not None:
                lines = text.splitlines(keepends=True)
                if type(first) is not int or type(last) is not int or not 1 <= first <= last <= len(lines):
                    raise ValueError("invalid line range")
                text = "".join(lines[first-1:last])
            if excerpt not in text:
                raise ValueError("excerpt not present in specified source range")
        except (OSError, ValueError, TypeError, KeyError) as exc:
            errors.append(f"record {i}: {exc}")
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    args = p.parse_args()
    try:
        errors = verify(args.manifest)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    for error in errors:
        print(error)
    print("FAIL" if errors else "PASS: literal excerpts found; review meaning and disclosure separately")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
