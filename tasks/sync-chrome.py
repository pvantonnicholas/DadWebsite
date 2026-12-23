#!/usr/bin/env python3
"""Write the shared masthead, archive band and footer into marked regions.

Only files that already contain the markers are changed. A second run is a
no-op. Content outside the markers is never edited.

  python3 tasks/sync-chrome.py           # write
  python3 tasks/sync-chrome.py --check   # exit 1 if anything would change
  python3 tasks/sync-chrome.py --diff    # show diffs, do not write
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MARKERS = (
    "SITE-HEADER",
    "ARCHIVE-HOOK",
    "WORLD-INVITE",
    "WORLD-INVITE-FEATURE",
    "SITE-FOOTER",
)

# Pages the script knows by name. daily/s*/day*.htm is added by pattern.
# A file is edited only when it already contains well-formed markers.
NAMED = [
    "index.html",
    "home.htm",
    "about.htm",
    "around-world.htm",
    "family.htm",
    "faith.htm",
    "prayer.htm",
    "holy-spirit.htm",
    "tapes.htm",
    "thefruitofprayer.htm",
    "malaysia.htm",
    "update.htm",
    "thelordismylight.htm",
    "cutler.htm",
    "scholar.htm",
    "clinicalscience.htm",
    "malaysianews.htm",
    "Christmas2013.htm",
    "book/chapter1.htm",
    "events/malaysia.htm",
    "testimonies/index.htm",
    "testimonies/prophecies/index.htm",
    "profiles/oriental.htm",
    "profiles/benedict.htm",
    "profiles/jannine.htm",
    "profiles/dietitian.htm",
    "profiles/saida_modelling.htm",
    "profiles/kajumba.htm",
    "profiles/baloo.htm",
    "daily/index.htm",
    "daily/master-modern-template.htm",
    "alfred.htm",
    "ITINERARY.htm",
    "404.html",
] + [f"daily/s{n}/index.htm" for n in range(1, 9)]

NAV = [
    ("/", "Home"),
    ("about.htm", "About Us"),
    ("daily/index.htm", "Daily Readings"),
    ("faith.htm", "Faith &amp; Prayer"),
    ("family.htm", "Family &amp; Heritage"),
    ("tapes.htm", "Watch &amp; Listen"),
    ("update.htm", "Letters &amp; Updates"),
    ("around-world.htm", "Around the World"),
]


class Malformed(Exception):
    pass


def candidates():
    seen = []
    for rel in NAMED:
        path = ROOT / rel
        if path.is_file():
            seen.append(rel)
    for path in sorted((ROOT / "daily").glob("s*/day*.htm")):
        rel = path.relative_to(ROOT).as_posix()
        if rel not in seen:
            seen.append(rel)
    return seen


def skipped(rel: str) -> bool:
    name = Path(rel).name
    if rel.startswith("archive/") or "/archive/" in rel:
        return True
    if name.endswith(".original") or "backup" in name.lower():
        return True
    if name.endswith("-preview.htm"):
        return True
    return False


def prefix_for(rel: str) -> str:
    depth = rel.count("/")
    return "../" * depth


def is_current(rel: str, href: str) -> bool:
    if href == "/":
        return rel in ("index.html", "home.htm", "index.htm")
    if href == "daily/index.htm":
        return rel.startswith("daily/")
    if href.endswith("/index.htm"):
        return rel.startswith(href[: -len("index.htm")])
    return rel == href


def nav_href(rel: str, href: str) -> str:
    if rel == "404.html" and href == "around-world.htm":
        return "/" + href
    if href == "/":
        return "/"
    return prefix_for(rel) + href


def header_html(rel: str) -> str:
    prefix = prefix_for(rel)
    lines = []
    for index, (href, label) in enumerate(NAV):
        current = ' aria-current="page"' if is_current(rel, href) else ""
        piece = f'<a href="{nav_href(rel, href)}"{current}>{label}</a>'
        if index < len(NAV) - 1:
            piece += "<span>·</span>"
        lines.append("        " + piece)
    nav = "\n".join(lines)
    return f"""  <a class="skip" href="#reading">Skip to the reading</a>
  <header class="masthead">
    <div class="wrap">
      <p class="dateline">Est. 1 August 2002 · Kuala Lumpur · London · Malaysia</p>
      <a class="nameplate" href="/">ANTON <span class="amp">&amp;</span> SAIDA NICHOLAS</a>
      <p class="motto">“The Lord is My Shepherd; I shall not want.” — Psalm 23:1</p>
      <nav class="section-nav" aria-label="Sections">
{nav}
      </nav>
    </div>
  </header>"""


def archive_html(rel: str) -> str:
    prefix = prefix_for(rel)
    return f"""    <section class="archive-hook" aria-labelledby="archive-heading">
      <h2 id="archive-heading">Behind These Readings</h2>
      <p>View our pictures on the <a href="/">home page</a></p>
      <p>We need to plant here without any optional caveats the challenging words of A. W. Tozer, "It is doubtful that God can use anyone greatly until He has hurt him deeply".</p>
      <p>So <a href="{prefix}book/chapter1.htm">read</a> what the Nicholas family had to persevere through.</p>
      <div class="hook-item">
        <img src="{prefix}images/profiles/grad_val.jpg" alt="Paul's graduation ceremony" loading="lazy">
        <p>Paul graduated with an Honours Degree in his Mathematics tripos from Christ's College, University of Cambridge, 1st July 2005.</p>
      </div>
      <div class="hook-item">
        <img src="{prefix}images/profiles/grad_jvn.jpg" alt="Jannine being admitted to her BA on 28 June 2012" loading="lazy">
        <div>
          <div class="latin">
            <input class="latin-toggle" type="checkbox" id="spoken">
            <label for="spoken">Spoken words</label>
            <div class="latin-body">
              <p>"Auctoritate mihi commissa admitto te ad gradum Baccalaurei in Artibus, in nomine Patris et Filii et Spiritus Sancti."</p>
              <p>"By the authority committed to me, I admit you to the degree of Bachelor of Arts in the name of the Father and of the Son and of the Holy Spirit."</p>
            </div>
          </div>
        </div>
      </div>
      <div class="hook-item">
        <img src="{prefix}images/daily/grandpa.jpg" alt="My Dad Albert A Nicholas" loading="lazy">
        <p>It was my father's Dad, B. P. Nicholas between the years of 1918–1920, who commenced his first monetary business in Ipoh, Perak, Malaya. Please read more: <a href="{prefix}profiles/oriental.htm">Press Link</a></p>
      </div>
    </section>"""


def world_invite_html(rel: str) -> str:
    prefix = prefix_for(rel)
    return f"""<a class="world-invite" id="visitor-map" href="{prefix}around-world.htm">
  <img src="{prefix}assets/world-mini.svg" alt="" width="1200" height="545" loading="lazy">
  <span><strong>Around the World</strong>
    <span>Visitors from 171 countries and territories across six continents</span>
    <em>Explore the world map <span aria-hidden="true">→</span></em>
  </span>
</a>"""


def world_invite_feature_html(rel: str) -> str:
    prefix = prefix_for(rel)
    return f"""<section class="world-invite-feature" aria-labelledby="world-feature-heading">
  <a class="world-invite world-invite--feature" id="visitor-map" href="{prefix}around-world.htm">
    <img src="{prefix}assets/world-mini.svg" alt="" width="1200" height="545" loading="lazy">
    <div class="world-invite-feature-copy">
      <p class="kicker" id="world-feature-heading">Around the World</p>
      <ul>
        <li><strong>50,168</strong> recorded visitors</li>
        <li><strong>171</strong> countries and territories</li>
        <li><strong>6</strong> continents</li>
      </ul>
      <em>Explore the world map <span aria-hidden="true">→</span></em>
    </div>
  </a>
</section>"""


def footer_html(rel: str) -> str:
    prefix = prefix_for(rel)
    return f"""  <footer>
    <div class="wrap">
      © Anton Nicholas · Blessed and inaugurated 1 August 2002
      <div class="footer-links">
        <a href="/">Home</a> ·
        <a href="{prefix}thefruitofprayer.htm">The Fruit of Prayer</a> ·
        <a href="https://nicholaslondon.org">Paul Nicholas</a> ·
        <a href="https://twitter.com/AntonNicholas1">@AntonNicholas1</a>
      </div>
      <button hidden type="button" id="visitor-settings" aria-controls="visitor-choice" aria-expanded="false" style="background:transparent;color:inherit;font:inherit;border:0;text-decoration:underline;cursor:pointer;padding:.35rem">Visitor privacy settings</button>
    </div>
  </footer>
  <script defer src="{prefix}assets/js/visitor-choice.js"></script>"""


BODIES = {
    "SITE-HEADER": header_html,
    "ARCHIVE-HOOK": archive_html,
    "WORLD-INVITE": world_invite_html,
    "WORLD-INVITE-FEATURE": world_invite_feature_html,
    "SITE-FOOTER": footer_html,
}


def region(name: str, body: str) -> str:
    return f"<!-- {name}:START -->\n{body}\n<!-- {name}:END -->"


def marker_span(text: str, name: str):
    start = f"<!-- {name}:START -->"
    end = f"<!-- {name}:END -->"
    s_count = text.count(start)
    e_count = text.count(end)
    if s_count == 0 and e_count == 0:
        return None
    if s_count != 1 or e_count != 1:
        raise Malformed(f"{name} appears {s_count} / {e_count} times")
    s_at = text.find(start)
    e_at = text.find(end)
    if e_at < s_at:
        raise Malformed(f"{name} ends before it starts")
    return s_at, e_at + len(end)


def rewrite(text: str, rel: str) -> str:
    present = []
    for name in MARKERS:
        try:
            span = marker_span(text, name)
        except Malformed as exc:
            raise Malformed(f"{rel}: {exc}") from exc
        if span:
            present.append(name)
    if not present:
        return text
    if "SITE-HEADER" not in present or "SITE-FOOTER" not in present:
        raise Malformed(f"{rel}: header and footer markers must both be present")
    # Replace from the end so earlier offsets stay valid.
    for name in reversed(MARKERS):
        span = marker_span(text, name)
        if not span:
            continue
        start, end = span
        if name in ("WORLD-INVITE", "WORLD-INVITE-FEATURE"):
            if should_sync_world_marker(rel, name):
                text = text[:start] + region(name, BODIES[name](rel)) + text[end:]
            else:
                text = text[:start] + text[end:]
            continue
        text = text[:start] + region(name, BODIES[name](rel)) + text[end:]
    return text


def should_sync_world_marker(rel: str, name: str) -> bool:
    if name == "WORLD-INVITE-FEATURE":
        return rel in ("index.html", "home.htm")
    if name != "WORLD-INVITE":
        return False
    if rel in ("index.html", "home.htm", "around-world.htm", "404.html"):
        return False
    if rel == "book/chapter1.htm":
        return False
    if rel == "daily/index.htm":
        return False
    if rel.startswith("daily/") and rel.endswith("/index.htm"):
        return False
    return True


def is_redirect(text: str) -> bool:
    return 'http-equiv="refresh"' in text.lower()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="exit 1 if any marked file would change")
    parser.add_argument("--diff", action="store_true", help="print unified diffs; do not write")
    args = parser.parse_args()

    changed = []
    errors = []
    for rel in candidates():
        if skipped(rel):
            continue
        path = ROOT / rel
        original = path.read_text(encoding="utf-8")
        if is_redirect(original):
            if "SITE-HEADER:START" in original:
                errors.append(f"{rel}: redirect stub must not carry chrome markers")
            continue
        if "SITE-HEADER:START" not in original and "ARCHIVE-HOOK:START" not in original and "SITE-FOOTER:START" not in original:
            continue
        try:
            updated = rewrite(original, rel)
        except Malformed as exc:
            errors.append(str(exc))
            continue
        if updated == original:
            continue
        changed.append(rel)
        if args.diff or args.check:
            diff = difflib.unified_diff(
                original.splitlines(keepends=True),
                updated.splitlines(keepends=True),
                fromfile=f"a/{rel}",
                tofile=f"b/{rel}",
            )
            if args.diff:
                sys.stdout.writelines(diff)
        else:
            path.write_text(updated, encoding="utf-8")

    if errors:
        for message in errors:
            print(f"refusing: {message}", file=sys.stderr)
        return 1
    if args.check and changed:
        print("chrome drift:", ", ".join(changed), file=sys.stderr)
        return 1
    if not args.check and not args.diff:
        if changed:
            print("updated:", ", ".join(changed))
        else:
            print("chrome already in sync")
    elif args.check:
        print("chrome in sync")
    return 0


if __name__ == "__main__":
    sys.exit(main())
