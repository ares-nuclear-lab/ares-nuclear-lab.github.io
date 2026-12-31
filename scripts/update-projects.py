"""Generate the static Research page from the editable project records."""
from pathlib import Path
from html import escape
import json
import re

root = Path(__file__).resolve().parents[1]
projects = json.loads((root / "content/projects.json").read_text(encoding="utf-8"))
def title(p):
    return escape(p["title"])
def project_html(p):
    # Each project has one thrust and one student tag; a tag can list several students.
    students = ", ".join(p["students"]) if p["students"] else "To be confirmed"
    url = p["image"]
    assert (root / url).is_file(), f"Missing project image: {url}"
    heading_id = f' id="{escape(p["heading_id"], quote=True)}"' if p.get("heading_id") else ""
    style = f' project-image--{escape(p["image_style"], quote=True)}' if p.get("image_style") else ""
    credit = f'<span class="figure-credit">{escape(p["image_credit"])}</span>' if p.get("image_credit") else ""
    caption = f'<figcaption>{escape(p.get("image_caption", ""))}{credit}</figcaption>' if p.get("image_caption") or credit else ""
    lines = [
        f'    <section class="project" id="{escape(p["id"], quote=True)}">',
        f'      <figure class="project-figure"><div class="project-image{style}"><img src="{escape(url, quote=True)}" alt="{escape(p["image_alt"], quote=True)}" loading="lazy"></div>{caption}</figure>',
        '      <div class="project-copy">',
        f'        <h2{heading_id}>{title(p)}</h2>',
        '        <div class="project-tags">',
        f'          <span class="project-tag thrust-tag"><span class="tag-key">Thrust</span> {escape(p["thrust"])}</span>',
        f'          <span class="project-tag student-tag"><span class="tag-key">Students</span> {escape(students)}</span>',
        '        </div>',
        f'        <p>{escape(p["description"])}</p>',
    ]
    if p.get("support"):
        lines.append(f'        <p class="funding">Support · {escape(p["support"])}</p>')
    if p.get("collaboration"):
        lines.append(f'        <p class="project-collaboration">{escape(p["collaboration"])}</p>')
    links = p.get("related_links", [p["related_link"]] if p.get("related_link") else [])
    if links:
        lines.append('        <ul class="project-links">')
        for l in links:
            lines.append(f'          <li><a class="text-link" href="{escape(l["url"], quote=True)}">{escape(l["label"])}</a></li>')
        lines.append('        </ul>')
    lines.extend(['      </div>', '    </section>'])
    return "\n".join(lines)

path = root / "research.html"
src = path.read_text(encoding="utf-8")
start, end = "<!-- BEGIN PROJECT LIST -->", "<!-- END PROJECT LIST -->"
out, n = re.subn(re.escape(start) + r".*?" + re.escape(end),
                 lambda _: start + "\n" + "\n".join(project_html(p) for p in projects) + "\n    " + end,
                 src, flags=re.S)
assert n == 1, "Expected one project list marker pair"
path.write_text(out, encoding="utf-8")

# Regenerate member project links from the same source used by the Research page.
# Keep names, photos, degree groups, and other member information in team.html.
from html import unescape
team = root / "team.html"
if team.is_file():
    team_src = team.read_text(encoding="utf-8")
    markers = (r'(<div class="member-info"><h3>(.*?)</h3>.*?<!-- BEGIN MEMBER PROJECTS -->)'
               r'.*?(<!-- END MEMBER PROJECTS -->)')
    def member_links(match):
        name = unescape(match.group(2))
        associated = [p for p in projects if name in p["students"] or name in p.get("former_students", [])]
        links = ""
        if associated:
            entries = "".join(f'<li><a href="research.html#{escape(p["id"], quote=True)}">{escape(p["title"])}</a></li>' for p in associated)
            links = f'<ul class="member-projects" aria-label="Research projects">{entries}</ul>'
        return match.group(1) + links + match.group(3)
    team_src, n = re.subn(markers, member_links, team_src, flags=re.S)
    assert n > 0, "Expected member project link markers in team.html"
    team.write_text(team_src, encoding="utf-8")
