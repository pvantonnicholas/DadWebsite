#!/usr/bin/env python3
"""One-time helper: place WORLD-INVITE markers before sync-chrome.py fills them."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

WORLD_BLOCK_RE = re.compile(
    r'<a class="world-invite" id="visitor-map"[\s\S]*?</a>\s*',
    re.MULTILINE,
)
READING_NAV = '<nav class="reading-nav" aria-label="Readings">'
FOOTER_MARK = "<!-- SITE-FOOTER:START -->"
FEATURE_MARK = "<!-- WORLD-INVITE-FEATURE:START -->\n<!-- WORLD-INVITE-FEATURE:END -->\n"
INVITE_MARK = "<!-- WORLD-INVITE:START -->\n<!-- WORLD-INVITE:END -->\n"


def skip_rel(rel: str) -> bool:
    if rel.startswith("archive/") or rel.startswith("Claude outputs/"):
        return True
    if rel.endswith("-preview.htm"):
        return True
    if rel == "around-world.htm":
        return True
    if rel == "404.html":
        return True
    if rel == "book/chapter1.htm":
        return True
    if rel == "daily/index.htm":
        return True
    if rel.startswith("daily/") and rel.endswith("/index.htm"):
        return True
    return False


def is_daily_day(rel: str) -> bool:
    return bool(re.match(r"daily/s\d+/day\d+\.htm$", rel))


def candidates() -> list[str]:
    out: list[str] = []
    paths = sorted(ROOT.rglob("*.htm"))
    paths += [ROOT / "index.html"]
    for path in paths:
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if skip_rel(rel):
            continue
        if "SITE-FOOTER:START" not in path.read_text(encoding="utf-8"):
            continue
        out.append(rel)
    return out


def install(rel: str) -> bool:
    path = ROOT / rel
    text = path.read_text(encoding="utf-8")
    original = text
    text = WORLD_BLOCK_RE.sub("", text)

    if rel in ("index.html", "home.htm"):
        if FEATURE_MARK.strip() not in text:
            text = text.replace(FOOTER_MARK, FEATURE_MARK + FOOTER_MARK, 1)
    elif is_daily_day(rel):
        if "WORLD-INVITE:START" not in text:
            if READING_NAV in text:
                text = text.replace(READING_NAV, INVITE_MARK + READING_NAV, 1)
            else:
                return False
    else:
        if "WORLD-INVITE:START" not in text:
            text = text.replace(FOOTER_MARK, INVITE_MARK + FOOTER_MARK, 1)

    if text == original:
        return False
    path.write_text(text, encoding="utf-8")
    return True


def main() -> None:
    changed = [rel for rel in candidates() if install(rel)]
    print(f"marker install: {len(changed)} files")
    for rel in changed:
        print(" ", rel)


if __name__ == "__main__":
    main()