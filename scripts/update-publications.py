"""Regenerate the full static publication list from the supplied bibliography."""
from pathlib import Path
from html import escape
import csv
import re
from collections import Counter

root = Path(__file__).resolve().parents[1]
with (root / "content/publications.tsv").open(encoding="utf-8", newline="") as f:
    records = list(csv.DictReader(f, delimiter="\t"))

assert records and all(r["year"].isdigit() and r["title"] and r["authors"] for r in records)
years = sorted({r["year"] for r in records}, reverse=True)
counts = Counter(r["year"] for r in records)
def author_text(names):
    return ", ".join(
        f'<strong>{escape(name)}</strong>' if name in {"Stefano Terlizzi", "S. Terlizzi"} else escape(name)
        for name in names.split("; ")
    )

def item(r):
    title = escape(r["title"])
    if r["url"]:
        title = f'<a href="{escape(r["url"], quote=True)}">{title}</a>'
    # Display the supplied venue and bibliographic identifiers, not invented ones.
    citation = f'<cite>{escape(r["venue"])}</cite>' if r["venue"] else ""
    if r["details"]:
        citation += (" · " if citation else "") + escape(r["details"])
    label = escape(r["type"])
    return (
        f'          <li class="publication-entry"><p class="publication-type">{label}</p>'
        f'<h3>{title}</h3><p class="publication-authors">{author_text(r["authors"])}</p>'
        + (f'<p class="publication-venue">{citation}</p>' if citation else "") + '</li>'
    )

def year_section(year):
    papers = [r for r in records if r["year"] == year]
    return "\n".join([
        f'      <section class="publication-year" id="year-{year}" aria-labelledby="heading-{year}">',
        f'        <h2 id="heading-{year}">{year}</h2>',
        '        <ul class="publication-entries">',
        *(item(r) for r in reversed(papers)),
        '        </ul>',
        '      </section>',
    ])

path = root / "publications.html"
src = path.read_text(encoding="utf-8")
def replace(marker, value):
    global src
    start = f"<!-- BEGIN {marker} -->"
    end = f"<!-- END {marker} -->"
    src, n = re.subn(re.escape(start) + r".*?" + re.escape(end),
                    lambda _: start + "\n" + value + "\n      " + end, src, flags=re.S)
    if n != 1:
        raise ValueError(f"Expected one generated {marker} block, found {n}")

replace("PUBLICATION COUNT", f'      <p class="publication-count">{len(records)} publications · {years[-1]}–{years[0]}</p>')
replace("PUBLICATION YEARS", "\n".join(f'        <li><a href="#year-{y}">{y}<span>{counts[y]}</span></a></li>' for y in years))
replace("PUBLICATION LIST", "\n".join(year_section(y) for y in years))
path.write_text(src, encoding="utf-8")
