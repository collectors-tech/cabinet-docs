#!/usr/bin/env python3
"""Zero-dependency static site builder for docs.cabinet.directory."""
from __future__ import annotations

import hashlib
import html
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_ORIGIN = "https://docs.cabinet.directory"
FEEDBACK_ORIGIN = "https://feedback.cabinet.directory"
LICENCE_ORIGIN = "https://licence.cabinet.directory"


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("Missing YAML frontmatter")
    meta: dict[str, str] = {}
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
        if ":" in lines[i]:
            k, v = lines[i].split(":", 1)
            meta[k.strip()] = v.strip()
    if end_idx is None:
        raise ValueError("Unterminated YAML frontmatter")
    return meta, "\n".join(lines[end_idx + 1 :]).strip()


def inline_md(text: str) -> str:
    escaped = html.escape(text, quote=False)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>',
        escaped,
    )
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    return escaped


def render_figure(slot_obj: dict) -> str:
    img_src = "/" + slot_obj["image"].lstrip("/")
    alt = html.escape(slot_obj["alt"], quote=True)
    caption = html.escape(slot_obj["caption"])
    sha_short = slot_obj["sha256"][:12]
    fb_url = html.escape(slot_obj["feedback_url"], quote=True)
    cap_id = html.escape(slot_obj["capture_id"])
    return (
        f'<figure class="doc-figure" data-capture="{cap_id}" data-sha256="{slot_obj["sha256"]}">\n'
        f'  <img src="{img_src}" alt="{alt}" loading="lazy" width="{slot_obj["width"]}" height="{slot_obj["height"]}">\n'
        f'  <figcaption>\n'
        f'    <span>{caption}</span>\n'
        f'    <span class="fig-meta">'
        f'<span class="fig-sha" title="SHA-256: {slot_obj["sha256"]}">sha256:{sha_short}</span>'
        f'<a class="fig-feedback" href="{fb_url}" target="_blank" rel="noopener noreferrer">Give feedback on this screenshot</a>'
        f'</span>\n'
        f'  </figcaption>\n'
        f'</figure>'
    )


def md_to_html(body: str, slots_by_name: dict[str, dict]) -> tuple[str, list[str]]:
    out: list[str] = []
    plain: list[str] = []
    lines = body.splitlines()
    in_ul = False
    in_ol = False

    def close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    for raw in lines:
        stripped = raw.strip()
        if not stripped:
            close_lists()
            continue
        ill = re.fullmatch(r"\{\{illustration:([a-z0-9-]+)\}\}", stripped)
        if ill:
            close_lists()
            slot_name = ill.group(1)
            if slot_name not in slots_by_name:
                raise KeyError(f"Unknown illustration slot: {slot_name}")
            out.append(render_figure(slots_by_name[slot_name]))
            plain.append(slots_by_name[slot_name]["caption"])
            continue
        if stripped.startswith("# "):
            close_lists()
            txt = stripped[2:].strip()
            out.append(f"<h1>{inline_md(txt)}</h1>")
            plain.append(txt)
        elif stripped.startswith("## "):
            close_lists()
            txt = stripped[3:].strip()
            slug = re.sub(r"[^a-z0-9]+", "-", txt.lower()).strip("-")
            out.append(f'<h2 id="{slug}">{inline_md(txt)}</h2>')
            plain.append(txt)
        elif stripped.startswith("### "):
            close_lists()
            txt = stripped[4:].strip()
            out.append(f"<h3>{inline_md(txt)}</h3>")
            plain.append(txt)
        elif stripped.startswith("> "):
            close_lists()
            txt = stripped[2:].strip()
            out.append(f"<blockquote><p>{inline_md(txt)}</p></blockquote>")
            plain.append(txt)
        elif stripped.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            txt = stripped[2:].strip()
            out.append(f"<li>{inline_md(txt)}</li>")
            plain.append(txt)
        elif re.match(r"^\d+\.\s+", stripped):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            txt = re.sub(r"^\d+\.\s+", "", stripped)
            out.append(f"<li>{inline_md(txt)}</li>")
            plain.append(txt)
        else:
            close_lists()
            out.append(f"<p>{inline_md(stripped)}</p>")
            plain.append(stripped)
    close_lists()
    return "\n".join(out), plain


def page_shell(title: str, description: str, active_nav: str, content_html: str) -> str:
    docs_cls = "active" if active_nav == "docs" else ""
    search_cls = "active" if active_nav == "search" else ""
    return (
        "<!DOCTYPE html>\n"
        "<html lang=\"en\">\n"
        "<head>\n"
        "  <meta charset=\"utf-8\">\n"
        "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"  <title>{html.escape(title)} — Cabinet Documentation</title>\n"
        f"  <meta name=\"description\" content=\"{html.escape(description, quote=True)}\">\n"
        "  <link rel=\"icon\" type=\"image/svg+xml\" href=\"/favicon.svg\" media=\"(prefers-color-scheme: light)\">\n"
        "  <link rel=\"icon\" type=\"image/svg+xml\" href=\"/favicon_light.svg\" media=\"(prefers-color-scheme: dark)\">\n"
        "  <link rel=\"icon\" type=\"image/png\" href=\"/favicon.png\" media=\"(prefers-color-scheme: light)\">\n"
        "  <link rel=\"icon\" type=\"image/png\" href=\"/favicon_light.png\" media=\"(prefers-color-scheme: dark)\">\n"
        "  <link rel=\"icon\" href=\"/favicon.ico\" sizes=\"any\">\n"
        "  <link rel=\"apple-touch-icon\" href=\"/apple-touch-icon.png\">\n"
        "  <link rel=\"stylesheet\" href=\"/assets/css/styles.css\">\n"
        "</head>\n"
        "<body>\n"
        "  <header class=\"topbar\">\n"
        "    <a class=\"brand\" href=\"/\">\n"
        "      <img src=\"/img/cabinet-icon.svg\" alt=\"Cabinet\" width=\"26\" height=\"26\">\n"
        "      <span>Cabinet</span>\n"
        "      <span class=\"brand-badge\">Docs</span>\n"
        "    </a>\n"
        "    <nav class=\"topbar-nav\" aria-label=\"Primary\">\n"
        f"      <a href=\"/docs/\" class=\"{docs_cls}\">Guides</a>\n"
        f"      <a href=\"/search/\" class=\"{search_cls}\">Search</a>\n"
        f"      <a href=\"{FEEDBACK_ORIGIN}/p/cabinet/screens\" target=\"_blank\" rel=\"noopener noreferrer\">Visual Feedback</a>\n"
        f"      <a href=\"{LICENCE_ORIGIN}\" target=\"_blank\" rel=\"noopener noreferrer\">Licence Portal</a>\n"
        "      <button id=\"theme-toggle\" class=\"theme-btn\" type=\"button\" aria-label=\"Toggle color theme\">Dark</button>\n"
        "    </nav>\n"
        "  </header>\n"
        f"{content_html}\n"
        "  <footer class=\"footer\">\n"
        "    <span>Cabinet Documentation · <strong>docs.cabinet.directory</strong></span>\n"
        "    <span><a href=\"/docs/\">All Guides</a><a href=\"/search/\">Search</a><a href=\"/llms.txt\">llms.txt</a>"
        f"<a href=\"{FEEDBACK_ORIGIN}/p/cabinet/screens\" target=\"_blank\" rel=\"noopener noreferrer\">Feedback</a></span>\n"
        "  </footer>\n"
        "  <script src=\"/assets/js/docs.js\"></script>\n"
        "</body>\n"
        "</html>\n"
    )


def build_sidebar(docs: list[dict], current_slug: str | None) -> str:
    groups: dict[str, list[dict]] = {}
    for d in docs:
        groups.setdefault(d["category"], []).append(d)
    parts = ['<aside class="sidebar" aria-label="Documentation navigation">']
    for cat, items in groups.items():
        parts.append('<div class="sidebar-group">')
        parts.append(f'<div class="sidebar-group-title">{html.escape(cat)}</div>')
        for it in items:
            cls = ' class="active"' if it["slug"] == current_slug else ""
            parts.append(f'<a href="/docs/{it["slug"]}/"{cls}>{html.escape(it["title"])}</a>')
        parts.append("</div>")
    parts.append("</aside>")
    return "\n".join(parts)


def git_rev_short() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, stderr=subprocess.DEVNULL, text=True
        ).strip()
        return out or "local-uncommitted"
    except Exception:
        return "local-uncommitted"


def main() -> int:
    ill_data = json.loads((ROOT / "content" / "illustrations.json").read_text(encoding="utf-8"))
    slots_by_name = {s["slot"]: s for s in ill_data["slots"]}

    docs: list[dict] = []
    for md_path in sorted((ROOT / "content" / "docs").glob("*.md")):
        meta, body = parse_frontmatter(md_path.read_text(encoding="utf-8"))
        rendered_html, plain_lines = md_to_html(body, slots_by_name)
        docs.append({
            "slug": meta["slug"],
            "order": int(meta["order"]),
            "category": meta["category"],
            "title": meta["title"],
            "summary": meta["summary"],
            "html": rendered_html,
            "plain": " ".join(plain_lines),
        })
    docs.sort(key=lambda d: d["order"])

    docs_dir = ROOT / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    search_dir = ROOT / "search"
    search_dir.mkdir(parents=True, exist_ok=True)

    cards_html = "\n".join(
        f'<a class="card" href="/docs/{d["slug"]}/"><span class="card-cat">{html.escape(d["category"])}</span><h3>{html.escape(d["title"])}</h3><p>{html.escape(d["summary"])}</p></a>'
        for d in docs
    )
    home_content = (
        "  <main>\n"
        "    <section class=\"hero\">\n"
        "      <h1>Cabinet Documentation</h1>\n"
        "      <p>Local-first desktop inventory and collection management for serialized collectibles and fungible stock — built with Rust, Slint, and SQLite WAL + FTS5.</p>\n"
        "      <div class=\"hero-actions\">\n"
        "        <a class=\"btn-primary\" href=\"/docs/getting-started/\">Start with Getting Started</a>\n"
        f"        <a class=\"btn-secondary\" href=\"/docs/\">Browse All {len(docs)} Guides</a>\n"
        "        <a class=\"btn-secondary\" href=\"/search/\">Search Docs</a>\n"
        "      </div>\n"
        "    </section>\n"
        f"    <section class=\"card-grid\" aria-label=\"Documentation guides\">{cards_html}</section>\n"
        "  </main>"
    )
    (ROOT / "index.html").write_text(
        page_shell("Home", "Official documentation for Cabinet desktop inventory and collection manager.", "home", home_content),
        encoding="utf-8", newline="\n",
    )

    guide_list = "".join(
        f'<li><strong><a href="/docs/{d["slug"]}/">{html.escape(d["title"])}</a></strong> — {html.escape(d["summary"])}</li>'
        for d in docs
    )
    docs_index_content = (
        f"  <main class=\"docs-shell\">{build_sidebar(docs, None)}"
        f"<article class=\"article\"><h1>Cabinet Guides</h1>"
        f"<p>Every guide below uses verified Linux UI captures from review round <code>{html.escape(ill_data['review_round'])}</code> "
        f"with direct SHA-256 provenance links into <a href=\"{FEEDBACK_ORIGIN}/p/cabinet/screens\" target=\"_blank\" rel=\"noopener noreferrer\">feedback.cabinet.directory</a>.</p>"
        f"<ul>{guide_list}</ul></article></main>"
    )
    (docs_dir / "index.html").write_text(
        page_shell("Guides", "Browse all Cabinet documentation guides.", "docs", docs_index_content),
        encoding="utf-8", newline="\n",
    )

    for idx, d in enumerate(docs):
        prev_link = (
            f'<a href="/docs/{docs[idx - 1]["slug"]}/">&larr; {html.escape(docs[idx - 1]["title"])}</a>'
            if idx > 0 else "<span></span>"
        )
        next_link = (
            f'<a href="/docs/{docs[idx + 1]["slug"]}/">{html.escape(docs[idx + 1]["title"])} &rarr;</a>'
            if idx + 1 < len(docs) else "<span></span>"
        )
        article_content = (
            f"  <main class=\"docs-shell\">{build_sidebar(docs, d['slug'])}"
            f"<article class=\"article\"><div class=\"card-cat\" style=\"margin-bottom:6px\">{html.escape(d['category'])}</div>"
            f"{d['html']}<nav class=\"pager\" aria-label=\"Guide pagination\">{prev_link}{next_link}</nav></article></main>"
        )
        out_dir = docs_dir / d["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            page_shell(d["title"], d["summary"], "docs", article_content),
            encoding="utf-8", newline="\n",
        )

    search_content = (
        "  <main class=\"docs-shell\"><aside class=\"sidebar\"><div class=\"sidebar-group-title\">Quick Links</div>"
        "<a href=\"/docs/\">All Guides</a><a href=\"/docs/getting-started/\">Getting Started</a>"
        "<a href=\"/docs/licensing/\">Licensing &amp; Offline Access</a><a href=\"/docs/backup-and-recovery/\">Backup &amp; Recovery</a></aside>"
        "<article class=\"article\"><h1>Search Documentation</h1>"
        "<input id=\"docs-search-input\" class=\"search-box\" type=\"search\" placeholder=\"Filter guides by keyword (e.g. Stackry, QR, Ed25519, VACUUM)...\" autofocus>"
        "<div id=\"docs-search-results\"></div></article></main>"
    )
    (search_dir / "index.html").write_text(
        page_shell("Search", "Search Cabinet documentation.", "search", search_content),
        encoding="utf-8", newline="\n",
    )

    search_index = [
        {
            "slug": d["slug"], "title": d["title"], "category": d["category"],
            "summary": d["summary"], "url": f"/docs/{d['slug']}/", "text": d["plain"],
        }
        for d in docs
    ]
    (ROOT / "search-index.json").write_text(json.dumps(search_index, indent=2) + "\n", encoding="utf-8", newline="\n")

    not_found_content = (
        "  <main class=\"hero\"><h1>Page not found</h1><p>That documentation page does not exist or has moved.</p>"
        "<div class=\"hero-actions\"><a class=\"btn-primary\" href=\"/docs/\">Browse Documentation</a>"
        "<a class=\"btn-secondary\" href=\"/search/\">Search Docs</a></div></main>"
    )
    (ROOT / "404.html").write_text(page_shell("Not Found", "Page not found.", "home", not_found_content), encoding="utf-8", newline="\n")

    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_ORIGIN}/sitemap.xml\n", encoding="utf-8", newline="\n")

    urls = ["/", "/docs/", "/search/"] + [f"/docs/{d['slug']}/" for d in docs]
    sitemap_entries = "\n".join(f"  <url><loc>{SITE_ORIGIN}{u}</loc></url>" for u in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{sitemap_entries}\n</urlset>\n",
        encoding="utf-8", newline="\n",
    )

    llms_lines = [
        "# Cabinet", "",
        "> Cabinet is a local-first desktop inventory and collection manager built with Rust, Slint, and SQLite WAL + FTS5 for serialized collectibles and fungible stock.", "",
        f"- [Full site text]({SITE_ORIGIN}/llms-full.txt): Published Cabinet documentation in one file.",
        f"- [Visual Feedback]({FEEDBACK_ORIGIN}/p/cabinet/screens): Approved UI capture review rounds.", "",
        "## Documentation", "",
    ] + [f"- [{d['title']}]({SITE_ORIGIN}/docs/{d['slug']}/): {d['summary']}" for d in docs]
    (ROOT / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8", newline="\n")

    llms_full_parts = ["# Cabinet Documentation (Full Text)", ""]
    for d in docs:
        llms_full_parts.append(f"## {d['title']} ({SITE_ORIGIN}/docs/{d['slug']}/)")
        llms_full_parts.append("")
        llms_full_parts.append(d["plain"])
        llms_full_parts.append("")
    (ROOT / "llms-full.txt").write_text("\n".join(llms_full_parts) + "\n", encoding="utf-8", newline="\n")

    published_exts = {".html", ".css", ".js", ".svg", ".png", ".jpg", ".jpeg", ".ico", ".xml", ".txt", ".json"}
    exclude_top = {".git", ".github", "content", "scripts"}
    exclude_files = {"site-output.json", "wrangler.json", "README.md", "SETUP-CHECKLIST.md", "CNAME", ".gitattributes", ".assetsignore"}
    files_map: dict[str, str] = {}
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        top = rel.split("/", 1)[0]
        if top in exclude_top or rel in exclude_files:
            continue
        if p.suffix.lower() not in published_exts:
            continue
        files_map[rel] = hashlib.sha256(p.read_bytes()).hexdigest()

    site_output = {
        "schema": 1,
        "generator": "cabinet-static-site/v1",
        "site_origin": SITE_ORIGIN,
        "review_round": ill_data["review_round"],
        "source_branch": "develop",
        "source_revision": ill_data["source_revision"],
        "public_revision": git_rev_short(),
        "files": files_map,
    }
    (ROOT / "site-output.json").write_text(json.dumps(site_output, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Built {len(docs)} guides and indexed {len(files_map)} static files in site-output.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
