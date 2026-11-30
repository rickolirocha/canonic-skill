#!/usr/bin/env python3
"""Check supported local Markdown links, imports and explicit Inputs paths.

No network or symlink traversal. Inline Markdown links (simple destinations),
relative imports and backticked paths under Inputs are supported; wiki links,
reference-style links and ambiguous syntax require manual review. Relative
Inputs paths are resolved beside the contract; use root: for workspace paths.
Missing working inputs are pending in design mode, errors in --ready mode.
"""
import argparse
import json
import os
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

SKIP = {".git", "node_modules", "__pycache__", ".pytest_cache", "_archive", "_templates"}
LINK = re.compile(r"!?\[[^\]\n]*\]\((<[^>\n]+>|[^)\s]+)\)")
TICK = re.compile(r"\x60([^\x60]+)\x60")
IMPORT = re.compile(r"^\s*@(\S+\.md)\s*$")
HEAD = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")


def visible_lines(text):
    fence = None
    for n, line in enumerate(text.splitlines(), 1):
        mark = re.match(r"^\s*(\x60{3,}|~{3,})", line)
        if mark:
            token = mark.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            yield n, line


def anchors(path):
    result, seen = set(), {}
    for _, line in visible_lines(path.read_text(encoding="utf-8-sig")):
        h = HEAD.match(line)
        if not h:
            continue
        slug = re.sub(r"[^\w\s-]", "", h.group(2).lower()).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        result.add(slug if count == 0 else f"{slug}-{count}")
    return result


def scan(root, ready=False):
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("workspace root must be a directory")
    issues = []
    checked = 0

    def add(file, n, target, status, reason):
        issues.append(dict(file=file.relative_to(root).as_posix(), line=n,
                           target=target, status=status, reason=reason))

    def check(file, n, raw, kind="link", optional=False, future=False):
        nonlocal checked
        checked += 1
        raw = raw.strip("<>")
        if any(c in raw for c in "{}*?"):
            add(file, n, raw, "manual", "placeholder or pattern")
            return
        if raw.startswith(("/", "~", "\\")) or re.match(r"^[A-Za-z]:[/\\]", raw):
            add(file, n, raw, "manual", "absolute or external path")
            return
        at_root = raw.startswith("root:")
        value = raw[5:] if at_root else raw
        uri = urlsplit(value)
        if uri.scheme or uri.netloc:
            add(file, n, raw, "manual", "external URL or URI")
            return
        origin = root if at_root else file.parent
        target = origin / unquote(uri.path) if uri.path else file
        try:
            resolved = target.resolve()
            if not resolved.is_relative_to(root):
                add(file, n, raw, "manual", "outside workspace")
                return
            # Never treat linked content as verified by this checker.
            relative = target.absolute().relative_to(root)
            probe = root
            for part in relative.parts:
                probe = probe / part
                if probe.is_symlink():
                    add(file, n, raw, "manual", "symlink in path")
                    return
            if not resolved.exists():
                state = "pending" if optional or (future and not ready) else "error"
                add(file, n, raw, state, "target missing")
            elif uri.fragment:
                if resolved.is_file() and resolved.suffix.lower() == ".md":
                    if unquote(uri.fragment) not in anchors(resolved):
                        add(file, n, raw, "manual", "anchor not found using Markdown heading heuristic")
                else:
                    add(file, n, raw, "manual", "unsupported fragment")
        except (OSError, ValueError, RuntimeError) as exc:
            add(file, n, raw, "manual", str(exc))

    for directory, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith(".")
                         and not (Path(directory) / d).is_symlink())
        for name in sorted(files):
            file = Path(directory) / name
            if file.suffix.lower() != ".md" or file.is_symlink():
                continue
            try:
                content = file.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError) as exc:
                add(file, 0, "", "error", str(exc))
                continue
            inputs = False
            for n, line in visible_lines(content):
                h = HEAD.match(line)
                if h:
                    inputs = h.group(2).strip().lower() in {"inputs", "entradas"}
                for m in LINK.finditer(line):
                    check(file, n, m.group(1))
                imp = IMPORT.match(line)
                if imp:
                    check(file, n, imp.group(1))
                if "[[" in line or re.search(r"\[[^\]]+\]\[[^\]]*\]", line):
                    add(file, n, "", "manual", "unsupported wiki or reference-style link")
                if inputs and re.match(r"^\s*[-*]\s", line):
                    lower = line.lower()
                    optional = bool(re.search(r"\b(optional|opcional)\b", lower))
                    future = bool(re.search(r"\b(working|future|future output|this run|artefato futuro)\b", lower)) and not bool(re.search(r"\b(reference|required|referência|obrigatório)\b", lower))
                    for m in TICK.finditer(line):
                        value = m.group(1)
                        if "/" in value or re.search(r"\.\w+$", value):
                            check(file, n, value, "input", optional, future)
    return {"checked": checked, "status": "fail" if any(i["status"] == "error" for i in issues) else "pass", "issues": issues}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--ready", action="store_true")
    p.add_argument("--format", choices=["text", "json"], default="text")
    args = p.parse_args()
    try:
        report = scan(args.root, args.ready)
    except ValueError as exc:
        p.error(str(exc))
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"{report['status']}: {report['checked']} supported references inspected")
        for i in report["issues"]:
            print(f"{i['status']} {i['file']}:{i['line']} {i['target']} — {i['reason']}")
    return int(report["status"] == "fail")


if __name__ == "__main__":
    raise SystemExit(main())
