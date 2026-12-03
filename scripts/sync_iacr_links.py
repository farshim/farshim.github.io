#!/usr/bin/env python3
"""Add local links for verified IACR PDFs in files/iacr/."""

import re
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "_pages/research.md"
DEST = ROOT / "files/iacr"
TITLE_LINK = re.compile(r'(?P<indent>\s*)<a class="pub__title" href="(?P<url>[^"]+)">')
EPRINT = re.compile(r"^/(\d{4})/(\d+)\.pdf$")
DB_URL = "https://iacr.org/cryptodb/data/paper.php?pubkey=30908"


def local_filename(url):
    parsed = urlparse(url)
    if parsed.netloc.lower() == "eprint.iacr.org":
        match = EPRINT.fullmatch(parsed.path)
        if match:
            return f"{match.group(1)}-{match.group(2)}.pdf"
    if parsed.netloc.lower() == "tosc.iacr.org" and parsed.path.endswith("/604/545/2008"):
        return "tosc-2017-604.pdf"
    if url == DB_URL:
        return "eurocrypt-2021-password-hashing-and-preprocessing.pdf"
    return None


def valid_pdf(path):
    if not path.is_file() or path.stat().st_size < 1024:
        return False
    with path.open("rb") as stream:
        return stream.read(5) == b"%PDF-"


def main():
    lines = PAGE.read_text().splitlines(keepends=True)
    updated = []
    linked = 0
    total = 0
    for line in lines:
        if 'class="pub__local pub__iacr-copy"' in line:
            continue
        updated.append(line)
        match = TITLE_LINK.match(line)
        if not match:
            continue
        name = local_filename(match.group("url"))
        if not name:
            continue
        total += 1
        if valid_pdf(DEST / name):
            updated.append(
                f'{match.group("indent")}<a class="pub__local pub__iacr-copy" '
                f'href="{{{{ "/files/iacr/{name}" | relative_url }}}}">'
                'PDF on this site</a>\n'
            )
            linked += 1
    result = "".join(updated)
    if result != "".join(lines):
        PAGE.write_text(result)
    print(f"Local IACR PDF links: {linked}/{total}")


if __name__ == "__main__":
    main()
