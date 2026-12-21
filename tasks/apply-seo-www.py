#!/usr/bin/env python3
"""Add www canonical tags and align Open Graph absolute URLs for public pages."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.antonnicholas.org.uk"

STUB_CANONICAL = {
    "trump.htm": f"{SITE}/testimonies/prophecies/index.htm",
    "step.htm": f"{SITE}/",
    "new.htm": f"{SITE}/",
    "anglicanchurches.htm": f"{SITE}/",
    "catholicchurches.htm": f"{SITE}/",
    "evangelicalchurches.htm": f"{SITE}/",
    "lutheranchurches.htm": f"{SITE}/",
    "methodistchurches.htm": f"{SITE}/",
    "index.htm": f"{SITE}/",
    "dietitian.htm": f"{SITE}/profiles/dietitian.htm",
    "NST.htm": f"{SITE}/malaysianews.htm",
    "events/index.htm": f"{SITE}/testimonies/prophecies/index.htm",
    "prophecies/index.htm": f"{SITE}/testimonies/prophecies/index.htm",
    "home.htm": f"{SITE}/",
}

SKIP = ("archive/", "-preview.htm", ".original", "Claude outputs/")


def skipped(rel: str) -> bool:
    return any(part in rel for part in SKIP)


def candidates() -> list[str]:
    out: list[str] = []
    for path in sorted(ROOT.rglob("*")):
        if path.suffix.lower() not in {".htm", ".html"}:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if skipped(rel):
            continue
        out.append(rel)
    return out


def canonical_for(rel: str) -> str:
    if rel in STUB_CANONICAL:
        return STUB_CANONICAL[rel]
    if rel in ("index.html", "home.htm"):
        return f"{SITE}/"
    return f"{SITE}/{rel}"


def upsert_canonical(text: str, url: str) -> str:
    tag = f'<link rel="canonical" href="{url}">'
    if re.search(r'<link\s+rel=["\']canonical["\']', text, re.I):
        text = re.sub(
            r'<link\s+rel=["\']canonical["\'][^>]*>',
            tag,
            text,
            count=1,
            flags=re.I,
        )
        return text
    m = re.search(r"<meta\s+name=[\"']viewport[\"'][^>]*>", text, re.I)
    if m:
        insert_at = m.end()
        return text[:insert_at] + "\n  " + tag + text[insert_at:]
    m = re.search(r"<meta\s+charset=[^>]*>", text, re.I)
    if m:
        insert_at = m.end()
        return text[:insert_at] + "\n  " + tag + text[insert_at:]
    return text


def align_absolute_urls(text: str) -> str:
    text = text.replace("https://antonnicholas.org.uk/", f"{SITE}/")
    text = text.replace("http://antonnicholas.org.uk/", f"{SITE}/")
    text = text.replace("http://www.antonnicholas.org.uk/", f"{SITE}/")
    return text


def align_og_url(text: str, rel: str) -> str:
    url = canonical_for(rel)
    text = re.sub(
        r'<meta\s+property=["\']og:url["\']\s+content=["\'][^"\']*["\']\s*>',
        f'<meta property="og:url" content="{url}">',
        text,
        count=1,
        flags=re.I,
    )
    return text


def process_file(rel: str) -> bool:
    path = ROOT / rel
    text = path.read_text(encoding="utf-8")
    updated = align_absolute_urls(text)
    updated = align_og_url(updated, rel)
    updated = upsert_canonical(updated, canonical_for(rel))
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        return True
    return False


def main() -> None:
    changed = [rel for rel in candidates() if process_file(rel)]
    print(f"Updated {len(changed)} files")
    for rel in changed:
        print(f"  {rel}")


if __name__ == "__main__":
    main()