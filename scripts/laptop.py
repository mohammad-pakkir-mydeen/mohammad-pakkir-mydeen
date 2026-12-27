"""Draws assets/laptop.svg, the laptop at the top of the README.

To change a skill, edit SCENES and run:  python scripts/laptop.py
Every skill needs a badge in assets/skills: its icon and colour come from there.
The landscapes (lands.json) are those of github.com/mohammad-pakkir-mydeen/portfolio-site.
"""
import base64
import json
import re
import xml.dom.minidom
from pathlib import Path

HERE = Path(__file__).parent
SKILLS = HERE.parent / "assets" / "skills"
LANDS = json.loads((HERE / "lands.json").read_text())

# Title, landscape, and the skills: name on the screen (| starts a second line) and file name.
SCENES = [
    ("Languages", "forest", [("Java", "java"), ("Python", "python"), ("SQL", "sql"), ("JavaScript", "javascript"), ("C", "c")]),
    ("Backend", "desert", [("Spring Boot", "spring-boot"), ("Flask", "flask"), ("Node.js", "node-js"), ("REST APIs", "rest-apis"), ("Elysia.js", "elysia-js"), ("Bun", "bun")]),
    ("AI and data", "ocean", [("MCP", "mcp"), ("LLM|integration", "llm-integration"), ("Agentic|workflows", "agentic-workflows"), ("NumPy", "numpy"), ("Pandas", "pandas"), ("scikit-learn", "scikit-learn"), ("PyTorch", "pytorch")]),
    ("Cloud", "winter", [("AWS Lambda", "aws-lambda"), ("DynamoDB", "dynamodb"), ("Cloud|Formation", "cloudformation"), ("CloudWatch", "cloudwatch"), ("IAM", "iam"), ("Railway", "railway")]),
    ("Databases", "farm", [("PostgreSQL", "postgresql"), ("MySQL", "mysql"), ("MongoDB", "mongodb"), ("MotherDuck", "motherduck"), ("DuckDB", "duckdb")]),
    ("Frontend", "autumn", [("React", "react"), ("Flutter", "flutter"), ("HTML", "html"), ("CSS", "css")]),
    ("DevOps", "forest", [("Docker", "docker"), ("Kubernetes", "kubernetes"), ("CI/CD", "ci-cd"), ("Git", "git"), ("GitHub", "github"), ("Linux", "linux")]),
    ("Testing and workflow", "winter", [("JUnit", "junit"), ("Mockito", "mockito"), ("Playwright", "playwright"), ("TDD", "tdd"), ("Claude Code", "claude-code"), ("OpenSpec", "openspec"), ("Spec-driven|development", "spec-driven-development")]),
]
SECONDS = 3.6
TOTAL = SECONDS * len(SCENES)

# The screen
X, Y, WIDTH, HEIGHT = 104, 30, 752, 470
TILE_W, TILE_H, GAP = 170, 122, 12


def icon(name):
    badge = (SKILLS / f"{name}.svg").read_text(encoding="utf8")
    colour = re.findall(r'<rect[^>]*fill="(#[0-9a-fA-F]+)"', badge)[-1]
    drawing = base64.b64decode(re.search(r"base64,([^\"]+)", badge)[1]).decode("utf8")
    drawing = re.sub(r"<title>.*?</title>|<\?xml.*?\?>", "", drawing, flags=re.S)
    tag = re.search(r"<svg[^>]*>", drawing)[0]
    clean = re.sub(r'\s(?:x|y|width|height)="[^"]*"', "", tag).replace("<svg", '<svg x="-15" y="-15" width="30" height="30"')
    return colour, drawing.replace(tag, clean, 1)


def tile(i, count, text, name):
    columns = 4 if count > 6 else min(3, count) if count != 4 else 4
    row, column = divmod(i, columns)
    rows = -(-count // columns)
    in_row = min(columns, count - row * columns)
    x = X + WIDTH / 2 + (column - (in_row - 1) / 2) * (TILE_W + GAP)
    y = Y + 232 + (row - (rows - 1) / 2) * (TILE_H + GAP)
    colour, drawing = icon(name)
    lines = text.split("|")
    label = "".join(f'<text y="{(34 if len(lines) == 1 else 24) + j * 22}">{line}</text>' for j, line in enumerate(lines))
    return (
        f'<g transform="translate({x:g} {y:g})"><g class="tile" style="--i:{i}">'
        f'<rect class="card" x="{-TILE_W / 2:g}" y="{-TILE_H / 2:g}" width="{TILE_W}" height="{TILE_H}" rx="16"/>'
        f'<g transform="translate(0 {-20 if len(lines) == 1 else -26})"><rect x="-26" y="-26" width="52" height="52" rx="14" fill="{colour}" stroke="#fff" stroke-opacity=".3"/>{drawing}</g>'
        f"{label}</g></g>"
    )


def land(name):
    colours, scale = LANDS[name]["colours"], WIDTH / 1460
    sea = name == "ocean"
    out = [f'<rect x="{X}" y="{Y}" width="{WIDTH}" height="{HEIGHT}" fill="url(#sky-{name})"/>']
    if sea:
        out.append(f'<path d="M{X + 120} {Y}h70l-150 {HEIGHT}h-130zM{X + 330} {Y}h100l-90 {HEIGHT}h-150zM{X + 580} {Y}h60l-20 {HEIGHT}h-120z" fill="url(#ray)"/>')
    else:
        out.append(f'<g class="sun"><circle cx="{X + 610}" cy="{Y + 210}" r="150" fill="{colours["sun"]}" opacity=".16"/><circle cx="{X + 610}" cy="{Y + 210}" r="82" fill="{colours["sun"]}" opacity=".9"/></g>')
    for i, layer in enumerate(LANDS[name]["layers"]):
        if sea and i == 0:
            continue
        paths = "".join(
            f'<path d="{layer[part]}" fill="{colours[colour]}"/>'
            for part, colour in (("body", f"land-{i + 1}"), ("light", "land-light"), ("glow", "lamp"))
            if part in layer
        )
        out.append(f'<g class="land" style="--i:{i}"><g transform="translate({X} {Y + HEIGHT - 360 * scale:g}) scale({scale:.4f})">{paths}</g></g>')
    return f'<g id="{name}">{"".join(out)}</g>'


def sky(name):
    c = LANDS[name]["colours"]
    stops = (c["water-top"], c["water-low"], c["water-deep"]) if name == "ocean" else (c["sky-top"], c["sky-mid"], c["sky-low"])
    ends = (0, 0.75, 1.3) if name == "ocean" else (0, 0.58, 0.92)
    return f'<linearGradient id="sky-{name}" x2="0" y2="1">' + "".join(f'<stop offset="{min(e, 1)}" stop-color="{s}"/>' for e, s in zip(ends, stops)) + "</linearGradient>"


def scene(i):
    title, place, skills = SCENES[i]
    dots = "".join(
        f'<rect x="{X + WIDTH / 2 + (j - (len(SCENES) - 1) / 2) * 20 - (13 if j == i else 4):g}" y="{Y + HEIGHT - 26}" width="{26 if j == i else 8}" height="8" rx="4" fill="#fff" opacity="{1 if j == i else 0.55}"/>'
        for j in range(len(SCENES))
    )
    tiles = "".join(tile(j, len(skills), *skill) for j, skill in enumerate(skills))
    return (
        f'<g class="scene" style="--s:{i}"><use href="#{place}"/><rect x="{X}" y="{Y}" width="{WIDTH}" height="{HEIGHT}" fill="#000" opacity=".12"/>'
        f'<text class="title" x="{X + WIDTH / 2}" y="{Y + 66}">{title}</text>{tiles}{dots}</g>'
    )


def keys():
    """Rows of keys, narrower towards the screen."""
    out = []
    for row in range(4):
        y, half = 520 + row * 11.5, 318 + row * 9
        count = 14
        step = half * 2 / count
        widths = [(k, 1) for k in range(count)] if row < 3 else [(0, 1), (1, 1), (2, 1), (3, 1), (4, 6), (10, 1), (11, 1), (12, 1), (13, 1)]
        out += [f'<rect x="{480 - half + k * step + 2:.1f}" y="{y}" width="{step * w - 4:.1f}" height="8.5" rx="2.5"/>' for k, w in widths]
    return "".join(out)


names = "; ".join(f"{title}: {', '.join(text.replace('Cloud|F', 'CloudF').replace('|', ' ') for text, _ in skills)}" for title, _, skills in SCENES)
places = dict.fromkeys(place for _, place, _ in SCENES)
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 636" role="img" aria-label="A laptop that shows my skills. {names}">
<style>
text{{font:600 21px -apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;fill:#fff;text-anchor:middle}}
.title{{font-size:42px;font-weight:750;letter-spacing:-.8px}}
.card{{fill:#050c14;fill-opacity:.62;stroke:#fff;stroke-opacity:.2}}
.scene{{opacity:0;animation:scene {TOTAL:g}s calc(var(--s)*{SECONDS}s - .7s) linear infinite backwards}}
.scene:first-of-type{{animation-delay:-.7s}}
.tile{{animation:tile {TOTAL:g}s calc(var(--p,0)*1s + var(--i)*.07s) cubic-bezier(.16,1,.3,1) infinite both}}
@keyframes scene{{0%{{opacity:0}}{60 / TOTAL:.2f}%,{(SECONDS + 0.1) / TOTAL * 100:.2f}%{{opacity:1}}{(SECONDS + 0.7) / TOTAL * 100:.2f}%,to{{opacity:0}}}}
@keyframes tile{{0%{{opacity:0;transform:translateY(34px) scale(.86)}}{90 / TOTAL:.2f}%,to{{opacity:1;transform:none}}}}
{"".join(f'.scene[style="--s:{i}"]{{--p:{i * SECONDS - 0.7 + (0 if i == 0 else 0.15):g}}}' for i in range(len(SCENES)))}
@media (prefers-reduced-motion:reduce){{.scene,.tile{{animation:none}}.scene[style="--s:0"]{{opacity:1}}}}
</style>
<defs>
<clipPath id="screen"><rect x="{X}" y="{Y}" width="{WIDTH}" height="{HEIGHT}" rx="8"/></clipPath>
<linearGradient id="metal" x2="0" y2="1"><stop stop-color="#c9ced6"/><stop offset="1" stop-color="#8f97a3"/></linearGradient>
<linearGradient id="edge" x2="0" y2="1"><stop stop-color="#e6e9ee"/><stop offset="1" stop-color="#6d7480"/></linearGradient>
<linearGradient id="ray" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".2"/><stop offset=".8" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="shine" x2="1" y2="1"><stop stop-color="#fff" stop-opacity=".1"/><stop offset=".42" stop-color="#fff" stop-opacity=".02"/><stop offset=".43" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="shadow"><stop stop-color="#000" stop-opacity=".42"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
{"".join(sky(place) for place in places)}
{"".join(land(place) for place in places)}
</defs>
<ellipse cx="480" cy="606" rx="470" ry="26" fill="url(#shadow)"/>
<rect x="86" y="10" width="788" height="506" rx="24" fill="url(#edge)"/>
<rect x="89" y="13" width="782" height="502" rx="21" fill="#0b0d11"/>
<g clip-path="url(#screen)"><rect x="{X}" y="{Y}" width="{WIDTH}" height="{HEIGHT}" fill="#0b1a1c"/>
{"".join(scene(i) for i in range(len(SCENES)))}
<rect x="{X}" y="{Y}" width="{WIDTH}" height="{HEIGHT}" fill="url(#shine)"/></g>
<circle cx="480" cy="21.5" r="3" fill="#2d3440"/>
<path d="M112 511H848L934 594H26Z" fill="url(#metal)"/>
<path d="M150 516H810L852 568H108Z" fill="#5c6470" opacity=".35"/>
<g fill="#1a1e25">{keys()}</g>
<path d="M392 572H568L575 590H385Z" fill="#a9b0bb" stroke="#7d8591"/>
<path d="M26 594H934V600Q934 612 914 612H46Q26 612 26 600Z" fill="url(#edge)"/>
<path d="M410 594H550Q548 601 538 601H422Q412 601 410 594Z" fill="#6d7480"/>
</svg>
"""
xml.dom.minidom.parseString(svg)  # GitHub shows nothing if the drawing has a mistake.
(HERE.parent / "assets" / "laptop.svg").write_text(svg, encoding="utf8", newline="\n")
print(len(svg) // 1024, "KB")
