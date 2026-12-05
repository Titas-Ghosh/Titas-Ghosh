"""Shared look for every graphic on the profile.

Spectral palette on blue-black: each section owns one accent, the header
blends them. Fonts are embedded (subset WOFF as data: URIs) because GitHub
serves README images through its camo proxy as <img>, which loads nothing
external. SMIL + CSS keyframe animations work there; JS and :hover do not.
"""
import base64, json, random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# ── palette ────────────────────────────────────────────────────────────────
BG = "#040a07"        # page / card background
PANEL = "#0a1510"     # inner panels
PANEL2 = "#0f1f17"    # raised panels
LINE = "#1d3a2b"      # hairlines
TEXT = "#e8f5ee"
STEEL = "#a9c2b5"
MUTED = "#6e8f7f"

EMERALD = "#2be89a"   # sorcery  · primary
CYAN = "#3cc8f5"      # tech
VIOLET = "#a27bff"    # arcane
GOLD = "#f5c451"      # achievements
ROSE = "#ff5e87"      # security / alerts
ACCENTS = [EMERALD, CYAN, VIOLET, GOLD, ROSE]

# section → accent
SECTION = {"about": CYAN, "oss": EMERALD, "chronicle": VIOLET, "builds": GOLD,
           "arsenal": ROSE, "stats": CYAN, "council": VIOLET}


def load_data():
    return json.loads((ASSETS / "data.json").read_text())


FONTS = {  # class -> (family, file, weight, style, css font-family stack)
    "b": ("PlayfairI", "playfair-700i.woff", 700, "italic", "'PlayfairI',serif"),   # Didone italic: the name, big moments
    "d": ("Playfair", "playfair-700.woff", 700, "normal", "'Playfair',serif"),       # Didone caps: section titles, labels
    "s": ("Cormorant", "cormorant-600.woff", 600, "normal", "'Cormorant',serif"),     # elegant serif: prose
    "si": ("CormorantI", "cormorant-500i.woff", 500, "italic", "'CormorantI',serif"), # italic serif: subtitles, asides
}
MONO = [("JBM", "jbm-400.woff", 400), ("JBM", "jbm-700.woff", 700)]                # class "m": terminal text


def font_css(body=""):
    """Embed only the fonts the SVG body actually uses."""
    import re
    used = set(re.findall(r'class="([a-z]+)"', body)) or set(FONTS) | {"m"}
    def face(fam, file, weight, style="normal"):
        b = base64.b64encode((ASSETS / "fonts" / file).read_bytes()).decode()
        return (f"@font-face{{font-family:'{fam}';font-weight:{weight};font-style:{style};"
                f"src:url(data:font/woff;base64,{b}) format('woff');}}")
    css = []
    for cls, (fam, file, w, st, stack) in FONTS.items():
        if cls in used:
            css.append(face(fam, file, w, st) + f".{cls}{{font-family:{stack};font-weight:{w};font-style:{st}}}")
    if "m" in used:
        css += [face(f, fl, w) for f, fl, w in MONO] + [".m{font-family:'JBM',ui-monospace,monospace}"]
    return "".join(css)


_ADV = {}


def text_width(s, size, cls="s"):
    """Rendered width of a string in one of the embedded fonts (uses fontTools)."""
    if cls == "m":
        return len(s) * size * 0.6
    if cls not in _ADV:
        from fontTools.ttLib import TTFont
        f = TTFont(str(ASSETS / "fonts" / FONTS[cls][1]))
        cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
        _ADV[cls] = ({ch: hmtx[g][0] / upm for ch, g in ((chr(c), g) for c, g in cmap.items())}, 0.5)
    adv, dflt = _ADV[cls]
    return sum(adv.get(ch, dflt) for ch in s) * size


def wrap(s, size, maxw, cls="s"):
    """Greedy word-wrap by real glyph widths."""
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if cur and text_width(trial, size, cls) > maxw:
            lines.append(cur); cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def svg(w, h, body, title, css=""):
    """Wrap a body into a standalone SVG with fonts embedded."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title, {chr(34): "&quot;"})}">'
            f"<title>{escape(title)}</title><style>{font_css(body)}{css}</style>{body}</svg>")


def t(x, y, s, size, fill=TEXT, cls="m", weight=400, anchor="start", extra=""):
    """Text. cls: 'b' blackletter, 'd' decorative caps, 's' serif, 'si' italic serif, 'm' mono."""
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def defs(*extra):
    """Common defs: panel gradient #pg, glow filter #glow, soft glow #glow2."""
    return ("<defs>"
            f'<linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PANEL}"/>'
            f'<stop offset="1" stop-color="{BG}"/></linearGradient>'
            '<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<filter id="glow2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>'
            + "".join(extra) + "</defs>")


def chamfer_path(x, y, w, h, c):
    """Rectangle with cut (chamfered) corners — the house frame shape."""
    return (f"M{x+c} {y}H{x+w-c}L{x+w} {y+c}V{y+h-c}L{x+w-c} {y+h}H{x+c}L{x} {y+h-c}V{y+c}Z")


def arch_path(x, y, w, h, rise=None, r=None):
    """Gothic pointed-arch window: straight sides, two arcs meeting at a point on top.
    Larger r = flatter arcs and a sharper point."""
    rise = rise or w * 0.42
    r = r or w * 0.9
    return (f"M{x} {y+h}V{y+rise}A{r} {r} 0 0 1 {x+w/2} {y}A{r} {r} 0 0 1 {x+w} {y+rise}V{y+h}Z")


def curl(x, y, dx, dy, accent, scale=1.0, opacity=.9):
    """A filigree scroll that leaves (x, y) heading in direction (dx, dy)."""
    k = scale
    return (f'<path d="M{x} {y} c{dx*14*k} {dy*0} {dx*22*k} {dy*6*k} {dx*22*k} {dy*14*k} '
            f'c0 {dy*7*k} {-dx*6*k} {dy*10*k} {-dx*10*k} {dy*7*k} c{-dx*3*k} {-dy*2*k} {-dx*2*k} {-dy*7*k} {dx*3*k} {-dy*7*k}" '
            f'fill="none" stroke="{accent}" stroke-width="1.4" stroke-linecap="round" opacity="{opacity}"/>')


def frame(w, h, accent=CYAN, r=16):
    """House frame: chamfered double outline with filigree corners (not a plain box)."""
    c = 26
    out = [f'<path d="{chamfer_path(1, 1, w-2, h-2, c)}" fill="url(#pg)" stroke="{LINE}" stroke-width="1.5"/>',
           f'<path d="{chamfer_path(9, 9, w-18, h-18, c-6)}" fill="none" stroke="{accent}" stroke-opacity=".22" stroke-width="1"/>']
    for (x, y, dx, dy) in [(9, 9, 1, 1), (w - 9, 9, -1, 1), (9, h - 9, 1, -1), (w - 9, h - 9, -1, -1)]:
        # accent on the cut corner + two scrolls
        out.append(f'<path d="M{x} {y+dy*(c-6)} L{x+dx*(c-6)} {y}" stroke="{accent}" stroke-width="2.2"/>')
        out.append(curl(x + dx * (c - 6), y, dx, dy, accent, .8))
        out.append(curl(x, y + dy * (c - 6), dx, dy, accent, .8, .6))
    out.append(diamond(w / 2, 9, 5, accent))
    out.append(diamond(w / 2, h - 9, 5, accent))
    return "".join(out)


def flourish(cx, y, half, accent, gap=0):
    """Ornamental divider centred on cx: tapered rules + scrolls + a centre lozenge."""
    o = [f'<linearGradient id="fl{int(cx)}{int(y)}" x1="0" x2="1"><stop offset="0" stop-color="{accent}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{accent}"/></linearGradient>']
    g = f"url(#fl{int(cx)}{int(y)})"
    o.append(f'<path d="M{cx-half} {y} L{cx-gap-14} {y-1} L{cx-gap-14} {y+1} Z" fill="{g}"/>')
    o.append(f'<path d="M{cx+half} {y} L{cx+gap+14} {y-1} L{cx+gap+14} {y+1} Z" fill="{g}" transform="rotate(180 {cx+(half+gap+14)/2} {y})" />'
             if False else
             f'<path d="M{cx+gap+14} {y-1} L{cx+half} {y} L{cx+gap+14} {y+1} Z" fill="{accent}" opacity=".8"/>')
    o.append(curl(cx - gap - 14, y, -1, -1, accent, .6) + curl(cx - gap - 14, y, -1, 1, accent, .6))
    o.append(curl(cx + gap + 14, y, 1, -1, accent, .6) + curl(cx + gap + 14, y, 1, 1, accent, .6))
    if not gap:
        o.append(f'<path d="M{cx} {y-8} l8 8 l-8 8 l-8 -8z" fill="{BG}" stroke="{accent}" stroke-width="1.5"/>'
                 f'<circle cx="{cx}" cy="{y}" r="2.2" fill="{accent}"/>')
    return "".join(o)


def medallion(cx, cy, r, accent, spin=40):
    """Round medallion: tick ring that slowly turns, inner rings. Put content on top."""
    import math
    ticks = "".join(f"M{cx+(r-6)*math.cos(math.radians(a)):.1f} {cy+(r-6)*math.sin(math.radians(a)):.1f}"
                    f"L{cx+r*math.cos(math.radians(a)):.1f} {cy+r*math.sin(math.radians(a)):.1f}" for a in range(0, 360, 10))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r+6}" fill="{accent}" opacity=".06"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r-10}" fill="{PANEL}" stroke="{accent}" stroke-opacity=".5"/>'
            f'<g><path d="{ticks}" stroke="{accent}" stroke-width="1.3" opacity=".7"/>'
            f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{spin}s" repeatCount="indefinite"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r-14}" fill="none" stroke="{accent}" stroke-opacity=".25" stroke-dasharray="2 4"/>')


def title_row(label, sub, accent, x=40, y=56, w=1200):
    """Centred section title: decorative caps, italic serif subtitle, flourishes either side.
    Occupies roughly y-34 .. y+30; start content at y+50 or below."""
    cx = w / 2
    tw = text_width(label, 32, "d") + 8 * len(label) * 0.5
    return (t(cx, y, label, 32, TEXT, "d", 700, "middle", 'letter-spacing="4"')
            + flourish(cx, y - 11, min(300, cx - 60), accent, gap=tw / 2 + 4)
            + t(cx, y + 28, sub, 21, STEEL, "si", 500, "middle"))


def diamond(x, y, s, fill):
    return f'<path d="M{x} {y-s} l{s} {s} l{-s} {s} l{-s} {-s}z" fill="{fill}"/>'


def sparks(w, h, n, seed, colors=ACCENTS, y0=None):
    """Coloured sparks drifting upward (SMIL)."""
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x = rnd.uniform(0, w); r = rnd.uniform(0.8, 2.4); c = rnd.choice(colors)
        dur = rnd.uniform(5, 11); delay = -rnd.uniform(0, dur)
        rise = rnd.uniform(h * 0.45, h * 0.95); drift = rnd.uniform(-40, 40)
        ys = h + 5 if y0 is None else y0
        out.append(
            f'<circle cx="{x:.1f}" cy="{ys:.1f}" r="{r:.1f}" fill="{c}" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{drift:.0f} {-rise:.0f}" '
            f'dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.9;.6;0" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            "</circle>")
    return "".join(out)


def mono_width(s, size):
    """Width of a JetBrains Mono string (advance = 0.6em)."""
    return len(s) * size * 0.6
