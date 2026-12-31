"""Regenerate the static homepage highlights and news archive from one source."""
import json
from pathlib import Path
from html import escape
import re

root = Path(__file__).resolve().parents[1]
entries = json.loads((root / "content/news.json").read_text(encoding="utf-8"))

def title(entry):
    name = escape(entry["title"])
    return f'<a href="{escape(entry["url"], quote=True)}">{name}</a>' if entry["url"] else name

def home_card(e):
    return "\n".join([
        '        <article class="home-news-card">',
        f'          <p class="eyebrow ink-label">{escape(e["category"])}</p>',
        f'          <h3>{title(e)}</h3>',
        f'          <p>{escape(e["description"])}</p>',
        '        </article>',
    ])

def archive_item(e):
    label = escape(e["year"] or "ANS")
    return (f'        <li id="{escape(e["id"], quote=True)}"><span class="year">{label}</span>'
            f'<div><h3>{title(e)}</h3><p>{escape(e["description"])}</p></div></li>')

def replace(filename, marker, lines):
    path = root / filename
    src = path.read_text(encoding="utf-8")
    start = f"<!-- BEGIN {marker} -->"
    end = f"<!-- END {marker} -->"
    pattern = re.escape(start) + r".*?" + re.escape(end)
    result, count = re.subn(pattern, lambda _: start + "\n" + "\n".join(lines) + "\n        " + end, src, flags=re.S)
    if count != 1:
        raise ValueError(f"Missing or duplicate generated marker in {filename}")
    path.write_text(result, encoding="utf-8")

replace("index.html", "HOME NEWS", [home_card(e) for e in entries[:3]])
replace("news.html", "NEWS ARCHIVE", [archive_item(e) for e in entries])
