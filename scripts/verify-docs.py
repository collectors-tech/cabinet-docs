#!/usr/bin/env python3
"""Verify compiled cabinet-docs static output, internal links, image SHA-256s, and feedback deep links."""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
from html.parser import HTMLParser
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = pathlib.Path(__file__).resolve().parent.parent


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []
        self.srcs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        if attr_map.get("href"):
            self.hrefs.append(attr_map["href"])
        if attr_map.get("src"):
            self.srcs.append(attr_map["src"])


def main() -> int:
    errors: list[str] = []
    state = json.loads((ROOT / "site-output.json").read_text(encoding="utf-8"))
    if state.get("schema") != 1 or state.get("generator") != "cabinet-static-site/v1":
        errors.append("Unexpected site-output.json schema or generator")

    files_map: dict[str, str] = state["files"]
    allowed_exts = {".html", ".css", ".js", ".svg", ".png", ".jpg", ".jpeg", ".ico", ".xml", ".txt", ".json"}
    for rel, expected_sha in files_map.items():
        path = ROOT / rel
        if not path.is_file() or path.is_symlink():
            errors.append(f"Missing or symlinked file: {rel}")
            continue
        if path.suffix.lower() not in allowed_exts:
            errors.append(f"Disallowed extension in site-output.json: {rel}")
        actual_sha = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"SHA-256 mismatch for {rel}: expected {expected_sha}, got {actual_sha}")

    for required in ("index.html", "404.html", "favicon.svg", "favicon_light.svg", "favicon.ico", "favicon.png", "favicon_light.png", "apple-touch-icon.png", "img/cabinet-icon.svg", "docs/index.html", "search/index.html", "search-index.json", "llms.txt", "llms-full.txt", "sitemap.xml", "robots.txt"):
        if required not in files_map:
            errors.append(f"Required static artifact missing: {required}")

    ill_data = json.loads((ROOT / "content" / "illustrations.json").read_text(encoding="utf-8"))
    slot_sha_by_capture = {s["capture_id"]: s["sha256"] for s in ill_data["slots"]}
    for s in ill_data["slots"]:
        img_path = ROOT / s["image"]
        if not img_path.is_file():
            errors.append(f"Missing illustration image: {s['image']}")
            continue
        actual = hashlib.sha256(img_path.read_bytes()).hexdigest()
        if actual != s["sha256"]:
            errors.append(f"Illustration SHA-256 mismatch for {s['image']}: {actual} != {s['sha256']}")

    feedback_links_checked = 0
    for rel in files_map:
        if not rel.endswith(".html"):
            continue
        page = ROOT / rel
        raw = page.read_text(encoding="utf-8")
        if "docs/private/" in raw or "OPENBAO_" in raw:
            errors.append(f"Potential private/secret leak in {rel}")
        parser = LinkParser()
        parser.feed(raw)
        for target in parser.hrefs + parser.srcs:
            parsed = urlsplit(target)
            if parsed.scheme in ("http", "https"):
                if parsed.netloc == "feedback.cabinet.directory" and parsed.path == "/p/cabinet/screens" and parsed.query:
                    qs = parse_qs(parsed.query)
                    cap = (qs.get("capture") or [""])[0]
                    sha = (qs.get("sha256") or [""])[0]
                    rnd = (qs.get("round") or [""])[0]
                    if not cap or not sha or not rnd:
                        errors.append(f"Incomplete feedback link in {rel}: {target}")
                    elif slot_sha_by_capture.get(cap) != sha:
                        errors.append(f"Feedback link SHA mismatch in {rel} for {cap}")
                    else:
                        feedback_links_checked += 1
                continue
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            resolved = ROOT / unquote(parsed.path).lstrip("/") if parsed.path.startswith("/") else page.parent / unquote(parsed.path)
            if resolved.is_dir():
                resolved = resolved / "index.html"
            if not resolved.resolve().is_relative_to(ROOT) or not resolved.is_file():
                errors.append(f"Broken internal link in {rel}: {target}")

    leaked_md = list((ROOT / "docs").rglob("*.md"))
    if leaked_md:
        errors.append(f"Raw Markdown leaked into docs/: {leaked_md}")

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    print(
        f"OK: verified {len(files_map)} static files, {len(ill_data['slots'])} SHA-256 screenshots, "
        f"and {feedback_links_checked} feedback.cabinet.directory deep links (0 errors)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
