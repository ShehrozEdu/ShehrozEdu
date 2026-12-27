"""Draws the README cards, in a light and a dark version. Edit the text or colours, then:

    pip install fonttools
    python tiles/build.py

Fonts (SIL OFL) are downloaded once into tiles/.fonts and drawn as outlines,
because GitHub blocks web fonts inside images.
"""
import urllib.request
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
CACHE = HERE / ".fonts"
OFL = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
BODY = "schibstedgrotesk/SchibstedGrotesk%5Bwght%5D.ttf"
# name: (file, url, weight)
FONTS = {
    "display": ("display", "delagothicone/DelaGothicOne-Regular.ttf", None),
    "bold": ("body", BODY, 700),
    "body": ("body", BODY, 450),
    "mono": ("mono", "dmmono/DMMono-Medium.ttf", None),
}
INK, WHITE, BLUE, YELLOW = "#15203b", "#ffffff", "#2b50e8", "#ffc72e"
THEMES = {
    "light": dict(text=INK, soft="#59636e", card="#eff2f6", tint="#c8d5fb", blue=BLUE),
    "dark": dict(text="#f0f6fc", soft="#a3abb5", card="#1a212c", tint="#2c3c70", blue="#4468f2"),
}


def load(file, url, weight):
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"{file}.ttf"
    if not path.exists():
        urllib.request.urlretrieve(OFL + url, path)
    font = TTFont(path)
    if weight:
        font = instantiateVariableFont(font, {"wght": weight})
    return font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


LOADED = {name: load(*spec) for name, spec in FONTS.items()}


def text(s, x, y, size, fill, font="body", center=False):
    glyphs, cmap, upm = LOADED[font]
    k = size / upm
    if center:
        x -= sum(glyphs[cmap[ord(c)]].width for c in s) * k / 2
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        name = cmap[ord(c)]
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += glyphs[name].width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def rect(x, y, w, h, fill, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'


def circle(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def path(d, fill):
    return f'<path d="{d}" fill="{fill}"/>'


def tile(x, y, w, h, fill, *art):
    """A rounded tile. Art is drawn from the tile's own top-left corner and clipped to it."""
    clip = f"t{x}-{y}"
    return (
        f'<g transform="translate({x} {y})"><clipPath id="{clip}">{rect(0, 0, w, h, fill, 8)}</clipPath>'
        f'<g clip-path="url(#{clip})">{rect(0, 0, w, h, fill)}{"".join(art)}</g></g>'
    )


def save(name, w, h, label, draw):
    for theme, t in THEMES.items():
        (HERE / f"{name}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{escape(label)}</title>{''.join(draw(t))}</svg>\n",
            encoding="utf-8",
        )


# --- name: most letters are plain, a few sit on a shape ---------------------
S, STEP = 112, 120
CORNER = {
    "tl": f"M0 0H{S}A{S} {S} 0 0 1 0 {S}z",
    "tr": f"M{S} 0V{S}A{S} {S} 0 0 1 0 0z",
    "br": f"M{S} {S}H0A{S} {S} 0 0 1 {S} 0z",
    "bl": f"M0 {S}V0A{S} {S} 0 0 1 {S} {S}z",
}
# position in "SHEHROZBATT": (shape, colour, letter colour)
SHAPES = {
    0: ("br", "blue", WHITE),
    3: ("tl", "tint", None),
    5: ("disc", YELLOW, INK),
    8: ("bl", "tint", None),
    10: ("tr", "blue", WHITE),
}


def name(t):
    for i, ch in enumerate("SHEHROZBATT"):
        art, colour = [], t["text"]
        tile_fill = t["card"]
        if i in SHAPES:
            shape, fill, letter = SHAPES[i]
            fill, colour = t.get(fill, fill), letter or colour
            if fill == t["blue"]:  # white letter: the whole tile has to be dark enough
                tile_fill, fill = t["blue"], INK
            art.append(circle(S / 2, S / 2, S / 2, fill) if shape == "disc" else path(CORNER[shape], fill))
        art.append(text(ch, S / 2, 85, 78, colour, "display", center=True))
        yield tile(i % 7 * STEP, i // 7 * STEP, S, S, tile_fill, *art)
    yield text("Full-stack developer", 4 * STEP + 16, STEP + 54, 31, t["text"], "bold")
    yield text("Jammu, India", 4 * STEP + 16, STEP + 90, 24, t["soft"])


save("name", 832, 232, "Shehroz Batt, full-stack developer, Jammu, India", name)


# --- intro: a headline and the stack ----------------------------------------
STACK = ["TypeScript", "React", "Node", "Express", "MongoDB"]


def intro(t):
    yield text("I build web apps end to end,", 0, 46, 38, t["text"], "bold")
    yield text("from the API to the interface.", 0, 92, 38, t["soft"], "bold")
    x = 0
    for label in STACK:
        yield circle(x + 5, 131, 5, t["blue"])
        yield text(label, x + 20, 138, 21, t["text"], "mono")
        x += 20 + len(label) * 12.6 + 34


save("intro", 832, 156, "I build web apps end to end, from the API to the interface. " + ", ".join(STACK), intro)


# --- link buttons: 8px of empty space on the right, so four fit in one row ---
for file, label in [("try", "Try ejs2react"), ("npm", "npm"), ("linkedin", "LinkedIn"), ("email", "Email")]:
    main = file == "try"
    save(f"link-{file}", 210, 64, label, lambda t: [
        tile(0, 0, 202, 64, BLUE if main else t["card"], text(label, 101, 40, 23, WHITE if main else t["text"], "bold", center=True))
    ])


# --- ejs2react: the only solid colour card ----------------------------------
save("ejs2react", 832, 344, "ejs2react: moves Express and EJS apps to React and proves the pages still match", lambda t: [
    tile(
        0, 0, 832, 344, BLUE,
        path("M832 0V130A130 130 0 0 1 702 0z", INK),
        text("Personal project", 28, 42, 17, "#d5defc", "mono"),
        '<g transform="translate(0 26)">',
        text("ejs2react", 28, 72, 52, WHITE, "display"),
        text("Moves Express + EJS apps to React,", 28, 110, 24, WHITE),
        text("then proves the pages still match.", 28, 140, 24, WHITE),
        rect(28, 170, 364, 120, INK, 6),
        text("users.ejs", 46, 199, 16, "#b9c7f7", "mono"),
        text("<% for (const u of users) { %>", 46, 227, 17, WHITE, "mono"),
        text("  <li><%= u.name %></li>", 46, 250, 17, WHITE, "mono"),
        text("<% } %>", 46, 273, 17, WHITE, "mono"),
        rect(452, 170, 352, 120, WHITE, 6),
        text("Users.tsx", 482, 199, 16, BLUE, "mono"),
        text("{users.map((u, i) => (", 482, 227, 17, INK, "mono"),
        text("  <li key={i}>{u.name}</li>", 482, 250, 17, INK, "mono"),
        text("))}", 482, 273, 17, INK, "mono"),
        circle(422, 230, 30, YELLOW),
        rect(408, 220, 28, 7, INK), rect(408, 233, 28, 7, INK),
        "</g>",
    )
])


# --- work: a neutral overview card ------------------------------------------
WORK = [
    ("Frontend", ["React interfaces and", "shared components"]),
    ("AI features", ["Chat with live replies,", "and the APIs behind it"]),
    ("Performance", ["Faster builds and", "fewer API calls"]),
]


def work(t):
    art = [
        text("Work", 28, 42, 17, t["soft"], "mono"),
        text("GeniusMesh", 28, 90, 38, t["text"], "display"),
        text("Software Engineer, building a production web platform.", 28, 124, 22, t["soft"]),
    ]
    for (title, lines), x in zip(WORK, (28, 300, 572)):
        art += [
            rect(x, 156, 40, 6, t["blue"]),
            text(title, x, 200, 27, t["text"], "display"),
            *[text(line, x, 230 + i * 26, 20.5, t["soft"]) for i, line in enumerate(lines)],
        ]
    yield tile(0, 0, 832, 284, t["card"], *art)


save("work", 832, 284, "GeniusMesh, Software Engineer: frontend, AI features and performance", work)


# --- smaller cards: neutral, with one drawing each --------------------------
def project(name, title, lines, stack, art):
    save(name, 412, 292, f"{title}: {' '.join(lines)}", lambda t: [
        tile(
            0, 0, 412, 292, t["card"], *art(t),
            text(title, 24, 172, 31, t["text"], "display"),
            *[text(line, 24, 206 + i * 27, 21.5, t["soft"]) for i, line in enumerate(lines)],
            text(stack, 24, 268, 15.5, t["soft"], "mono"),
        )
    ])


project(
    "lawyer", "Find Your Lawyer", ["Search by city and legal field,", "book a slot, pay online."],
    "React, Node, MongoDB",
    lambda t: [
        rect(203, 36, 6, 90, t["text"]), rect(100, 37, 212, 6, t["text"]), rect(170, 120, 72, 6, t["text"]),
        f'<path d="M57 80l46-40 46 40M263 80l46-40 46 40" fill="none" stroke="{t["text"]}" stroke-width="3"/>',
        path("M55 80h96a48 44 0 0 1-96 0z", t["blue"]), path("M261 80h96a48 44 0 0 1-96 0z", t["tint"]),
        circle(206, 40, 12, t["text"]),
    ],
)
project(
    "mentor", "Mentoring", ["Helped full-stack and DSA", "students at 10x Academy."],
    "Nov 2022 to Aug 2023",
    lambda t: [
        rect(60, 98, 73, 28, t["tint"]), rect(133, 74, 73, 52, t["tint"]),
        rect(206, 50, 73, 76, t["blue"]), rect(279, 26, 73, 100, t["text"]),
        circle(169, 50, 16, t["text"]),
    ],
)
