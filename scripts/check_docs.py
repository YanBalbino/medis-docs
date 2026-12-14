#!/usr/bin/env python3
"""Offline documentation checks: strict JSON and generated local HTML targets."""

from __future__ import annotations

import argparse
import json
import math
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def strict_json(text: str) -> object:
    def reject_constant(value: str) -> None:
        raise ValueError(f"Non-finite JSON number: {value}")

    def unique_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def finite_float(value: str) -> float:
        result = float(value)
        if not math.isfinite(result):
            raise ValueError(f"Non-finite JSON number: {value}")
        return result

    return json.loads(
        text, parse_constant=reject_constant, parse_float=finite_float,
        object_pairs_hook=unique_keys,
    )


def json_blocks(text: str) -> list[tuple[int, str]]:
    """Return JSON fences, preserving line numbers and matching fence length."""
    blocks: list[tuple[int, str]] = []
    fence: str | None = None
    is_json = False
    start = 0
    body: list[str] = []
    for number, line in enumerate(text.splitlines(), 1):
        if fence is None:
            match = re.fullmatch(r"\s*(`{3,}|~{3,})\s*([^\s]*)\s*", line)
            if match:
                fence = match[1]
                is_json = match[2].lower() == "json"
                start = number
                body = []
        elif re.fullmatch(rf"\s*{re.escape(fence[0])}{{{len(fence)},}}\s*", line):
            if is_json:
                blocks.append((start, "\n".join(body)))
            fence = None
        else:
            body.append(line)
    if fence is not None:
        raise ValueError(f"Unclosed code fence at line {start}")
    return blocks


def check_json(docs: Path) -> tuple[list[str], int]:
    errors: list[str] = []
    count = 0
    for path in sorted(docs.rglob("*.md")):
        try:
            blocks = json_blocks(path.read_text(encoding="utf-8"))
        except ValueError as error:
            errors.append(f"{path}: {error}")
            continue
        for line, text in blocks:
            count += 1
            try:
                strict_json(text)
            except ValueError as error:
                errors.append(f"{path}:{line}: {error}")
    for path in sorted(docs.rglob("*.json")):
        count += 1
        try:
            strict_json(path.read_text(encoding="utf-8"))
        except ValueError as error:
            errors.append(f"{path}: {error}")
    return errors, count


class Page(HTMLParser):
    def __init__(self, text: str) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.targets: list[str] = []
        self.feed(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        for name in (("id", "name") if tag == "a" else ("id",)):
            value = values.get(name)
            if value:
                self.ids.add(value)
        for name in ("href", "src"):
            value = values.get(name)
            if value:
                self.targets.append(value)


def check_site(site: Path) -> tuple[list[str], int]:
    site = site.resolve()
    if not (site / "index.html").is_file():
        return [f"Missing built site: {site}/index.html (run mkdocs build first)"], 0
    pages = {
        path.resolve(): Page(path.read_text(encoding="utf-8"))
        for path in sorted(site.rglob("*.html"))
    }
    errors: list[str] = []
    for source, page in pages.items():
        for raw in page.targets:
            try:
                target = urlsplit(raw)
            except ValueError as error:
                errors.append(f"{source.relative_to(site)}: invalid URL {raw!r}: {error}")
                continue
            if target.scheme or target.netloc:
                continue  # External resources deliberately require no network.
            path = unquote(target.path)
            if not path:
                destination = source
            elif path.startswith("/"):
                destination = site / path.lstrip("/")
            else:
                destination = source.parent / path
            destination = destination.resolve()
            if not destination.is_relative_to(site):
                errors.append(f"{source.relative_to(site)}: target escapes site: {raw}")
                continue
            if destination.is_dir():
                destination = destination / "index.html"
            if not destination.is_file():
                errors.append(f"{source.relative_to(site)}: missing target: {raw}")
                continue
            if target.fragment and destination.suffix == ".html":
                fragment = unquote(target.fragment)
                if fragment not in pages[destination].ids:
                    errors.append(f"{source.relative_to(site)}: missing anchor: {raw}")
    return errors, len(pages)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docs-dir", type=Path, default=ROOT / "docs")
    parser.add_argument("--site-dir", type=Path, default=ROOT / "site")
    args = parser.parse_args()
    if not args.docs_dir.is_dir():
        parser.error(f"Missing docs directory: {args.docs_dir}")
    json_errors, json_count = check_json(args.docs_dir)
    site_errors, page_count = check_site(args.site_dir)
    errors = json_errors + site_errors
    for error in errors:
        print(f"ERROR: {error}")
    print(f"Checked {json_count} JSON examples/files and {page_count} HTML pages; {len(errors)} errors.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
