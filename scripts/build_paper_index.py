#!/usr/bin/env python3
"""Check the on-site PDF links and write llms.txt, an index of the papers.

Each on-site PDF link in _pages/ must point to a PDF in the repository. If
one does not, the script lists the broken links, exits with status 1 and
leaves llms.txt unchanged. Otherwise it writes llms.txt at the site root,
listing each paper on the publications page with the absolute URL of its
on-site PDF. Some AI agents look for llms.txt to find a site's content.
"""

import html
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "_pages"
RESEARCH = PAGES / "research.md"
CONFIG = ROOT / "_config.yml"
OUT = ROOT / "llms.txt"

SECTION = re.compile(r'<h2 class="section-title">(.*?)</h2>')
ENTRY = re.compile(r'<li class="pub">(.*?)</li>', re.S)
AUTHORS = re.compile(r'<span class="pub__authors">(.*?)</span>', re.S)
HREF = r'href="(\{\{.*?\}\}|[^"]*)"'
TITLE = re.compile(r'<a class="pub__title" ' + HREF + r'>(.*?)</a>', re.S)
LOCAL = re.compile(r'<a class="pub__local[^"]*" ' + HREF)
VENUE = re.compile(r'<span class="pub__venue">(.*?)</span>', re.S)
SITE_PATH = re.compile(r"""\{\{\s*['"](/[^'"]+)['"]\s*\|\s*relative_url\s*\}\}""")
PDF_LINK = re.compile(r"""href="(\{\{\s*['"]/[^'"]+\.pdf['"]\s*\|\s*relative_url\s*\}\})\"""")


def config_value(key):
    match = re.search(rf"^{key}\s*:\s*(.*?)\s*$", CONFIG.read_text(), re.M)
    value = match.group(1) if match else ""
    value = re.sub(r"\s+#.*$", "", value)
    return value.strip().strip('"')


def text(fragment):
    plain = re.sub(r"<[^>]+>", "", fragment)
    return " ".join(html.unescape(plain).split())


def site_path(href):
    match = SITE_PATH.fullmatch(href.strip())
    return match.group(1) if match else None


def valid_pdf(path):
    if not path.is_file() or path.stat().st_size < 1024:
        return False
    with path.open("rb") as stream:
        return stream.read(5) == b"%PDF-"


def broken_links():
    broken = []
    for page in sorted(PAGES.iterdir()):
        if not page.is_file():
            continue
        for href in PDF_LINK.findall(page.read_text()):
            path = site_path(href)
            if not valid_pdf(ROOT / path.lstrip("/")):
                broken.append(f"{page.relative_to(ROOT)}: {path}")
    return broken


def entries():
    """Yield (section, title, authors, venues, local path, source URL)."""
    source = RESEARCH.read_text()
    marks = [(m.start(), text(m.group(1))) for m in SECTION.finditer(source)]
    for match in ENTRY.finditer(source):
        section = next(
            (name for start, name in reversed(marks) if start < match.start()),
            "",
        )
        body = match.group(1)
        title = TITLE.search(body)
        authors = AUTHORS.search(body)
        local = LOCAL.search(body)
        href = title.group(1)
        path = site_path(local.group(1)) if local else site_path(href)
        external = None if site_path(href) else href
        yield (
            section,
            text(title.group(2)),
            text(authors.group(1)) if authors else "",
            [text(v) for v in VENUE.findall(body)],
            path,
            external,
        )


def main():
    broken = broken_links()
    if broken:
        print("On-site PDF links without a valid PDF:", file=sys.stderr)
        for line in broken:
            print(f"  {line}", file=sys.stderr)
        return 1

    url = config_value("url").rstrip("/")
    lines = [
        f"# {config_value('title')}",
        "",
        f"> {config_value('description')}",
        "",
        "Papers by Pooya Farshim. Each link below points to a PDF hosted on "
        "this site. The publication list is at "
        f"{url}/publications/.",
    ]
    current = None
    listed = 0
    skipped = []
    for section, title, authors, venues, path, external in entries():
        if not path:
            skipped.append(title)
            continue
        if section != current:
            lines += ["", f"## {section}", ""]
            current = section
        details = " ".join(
            part.rstrip(".") + "."
            for part in [authors, "; ".join(venues)]
            if part
        )
        line = f"- [{title}]({url}{path}): {details}"
        if external:
            line += f" Source: {external}"
        lines.append(line)
        listed += 1

    OUT.write_text("\n".join(lines) + "\n")
    print(f"llms.txt: {listed} papers with on-site PDFs")
    for title in skipped:
        print(f"  not listed, no on-site PDF: {title}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
