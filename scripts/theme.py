"""Shared look for every graphic on the profile: IRON x TERMINAL.

Iron-brutalist structure (steel plates, 3px borders, hard offset shadows,
rivets, one heavy headline face) carrying retro-terminal content (phosphor
glow, scanlines, monospace, typed lines, blinking cursors).

Palette: phosphor green leads, amber is the second voice, cyan a rare third.
Motion is deliberate and small: cursor blink, typed reveals, one ticker,
the emblem turning. No shimmer, no rainbow.

GitHub serves README images through camo as <img>: no JS, no external URLs,
no :hover. SMIL and CSS keyframes work. Fonts are embedded subsets that
contain only printable ASCII + "·—–•": draw arrows/checks/diamonds as paths.
"""
import base64, json, re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# ── palette ────────────────────────────────────────────────────────────────
BG = "#0a0f0c"        # card ground
PLATE = "#111915"     # iron plate
BAR = "#050806"       # title bars, wells, the CRT glass
STEEL = "#71837a"     # borders, rivets, labels
TEXT = "#dfe8e1"      # body text (bone with a green cast)
MUTED = "#5f7268"     # quiet text
DIM = "#2f6b4e"       # dim phosphor: prompts, comments

PHOS = "#39ff9c"      # phosphor green · primary
AMBER = "#ffb347"     # amber CRT · secondary
CYAN = "#58d6ff"      # cyan · rare third
RED = "#ff5e7a"       # errors only

# legacy names (older modules) → new palette
PANEL, PANEL2, LINE = PLATE, BAR, STEEL
EMERALD, GOLD, VIOLET, ROSE = PHOS, AMBER, CYAN, RED
ACCENTS = [PHOS, AMBER, CYAN]
SECTION = {"about": PHOS, "oss": PHOS, "chronicle": AMBER, "builds": PHOS, "arsenal": AMBER, "stats": CYAN}


def load_data():
    return json.loads((ASSETS / "data.json").read_text())


# ── fonts ──────────────────────────────────────────────────────────────────
# h = Archivo Black (headlines), v = VT323 (phosphor display: numbers, ticker,
# big terminal text), m = JetBrains Mono 400/700 (everything else).
FONTS = {
    "h": ("ArchivoBlack", "archivoblack-400.woff", 400, "'ArchivoBlack',Impact,sans-serif"),
    "v": ("VT323", "vt323-400.woff", 400, "'VT323',ui-monospace,monospace"),
}
ALIAS = {"d": "h", "b": "h", "s": "m", "si": "m"}   # old class names still render


def font_css(body=""):
    used = set(re.findall(r'class="([a-z]+)"', body)) or {"h", "v", "m"}
    used = {ALIAS.get(c, c) for c in used}

    def face(fam, file, weight):
        b = base64.b64encode((ASSETS / "fonts" / file).read_bytes()).decode()
        return (f"@font-face{{font-family:'{fam}';font-weight:{weight};"
                f"src:url(data:font/woff;base64,{b}) format('woff');}}")
    css = []
    for cls, (fam, file, w, stack) in FONTS.items():
        if cls in used:
            css.append(face(fam, file, w))
    css.append(face("JBM", "jbm-400.woff", 400) + face("JBM", "jbm-700.woff", 700))
    if "mi" in used:  # italic mono: quotes
        b = base64.b64encode((ASSETS / "fonts" / "jbm-400i.woff").read_bytes()).decode()
        css.append(f"@font-face{{font-family:'JBMI';font-style:italic;src:url(data:font/woff;base64,{b}) format('woff');}}"
                   ".mi{font-family:'JBMI',ui-monospace,monospace;font-style:italic}")
    rules = {"h": FONTS["h"][3], "v": FONTS["v"][3], "m": "'JBM',ui-monospace,monospace"}
    for cls, stack in rules.items():
        css.append(f".{cls}{{font-family:{stack}}}")
    for old, new in ALIAS.items():
        css.append(f".{old}{{font-family:{rules[new]};font-style:normal}}")
    return "".join(css)


def svg(w, h, body, title, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title, {chr(34): "&quot;"})}">'
            f"<title>{escape(title)}</title><style>{font_css(body)}{css}</style>{body}</svg>")


def t(x, y, s, size, fill=TEXT, cls="m", weight=400, anchor="start", extra=""):
    """Text. cls: 'h' headline (Archivo Black), 'v' phosphor (VT323), 'm' mono, 'mi' italic mono (quotes)."""
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


# ── measuring ──────────────────────────────────────────────────────────────
_ADV = {}


def text_width(s, size, cls="m"):
    cls = ALIAS.get(cls, cls)
    if cls in ("m", "mi"):
        return len(s) * size * 0.6
    if cls not in _ADV:
        from fontTools.ttLib import TTFont
        f = TTFont(str(ASSETS / "fonts" / FONTS[cls][1]))
        cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
        _ADV[cls] = {chr(c): hmtx[g][0] / upm for c, g in cmap.items()}
    return sum(_ADV[cls].get(ch, 0.5) for ch in s) * size


def mono_width(s, size):
    return len(s) * size * 0.6


def wrap(s, size, maxw, cls="m"):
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


# ── building blocks ────────────────────────────────────────────────────────
def defs(*extra):
    """#glow (phosphor bloom), #glow2 (soft halo), #sl (scanline pattern), #pg (plate fill)."""
    return ("<defs>"
            '<filter id="glow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="1.3" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<filter id="glow2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6"/></filter>'
            '<pattern id="sl" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" opacity=".28"/></pattern>'
            f'<linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PLATE}"/><stop offset="1" stop-color="{PLATE}"/></linearGradient>'
            + "".join(extra) + "</defs>")


def rivets(x, y, w, h, top=True, r=3.2):
    pts = [(x + 10, y + h - 10), (x + w - 10, y + h - 10)] + ([(x + 10, y + 10), (x + w - 10, y + 10)] if top else [])
    return "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{STEEL}"/>' for cx, cy in pts)


def plate(x, y, w, h, shadow=PHOS, title=None, tag=None, tag_color=None, off=9):
    """Iron plate: hard offset shadow, 3px steel border, rivets. With `title`,
    a terminal title bar (three square buttons + path + optional tag on the right).
    Content area starts at y+42 when titled."""
    s = [f'<rect x="{x+off}" y="{y+off}" width="{w}" height="{h}" fill="{shadow}"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PLATE}" stroke="{STEEL}" stroke-width="3"/>']
    if title:
        s.append(f'<rect x="{x+1.5}" y="{y+1.5}" width="{w-3}" height="40" fill="{BAR}"/>'
                 f'<line x1="{x}" y1="{y+42}" x2="{x+w}" y2="{y+42}" stroke="{STEEL}" stroke-width="3"/>')
        for i in range(3):
            s.append(f'<rect x="{x+16+i*22}" y="{y+14}" width="13" height="13" fill="none" stroke="{STEEL}" stroke-width="2"/>')
        s.append(t(x + 90, y + 28, title, 17, STEEL, weight=700))
        if tag:
            s.append(t(x + w - 18, y + 28, tag, 17, tag_color or shadow, weight=700, anchor="end"))
    s.append(rivets(x, y, w, h, top=not title))
    return "".join(s)


def frame(w, h, accent=PHOS, r=0, title=None, tag=None):
    """Full-card plate (leaves room for the offset shadow on the right/bottom)."""
    return plate(2, 2, w - 14, h - 14, accent, title, tag)


def scanlines(w, h):
    return f'<rect width="{w}" height="{h}" fill="url(#sl)" pointer-events="none"/>'


def cursor(x, y, w, h, color=PHOS, dur=1.1):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}">'
            f'<animate attributeName="opacity" values="1;0;1" dur="{dur}s" repeatCount="indefinite" calcMode="discrete"/></rect>')


def typed(x, y, s, size, fill=PHOS, begin=0.0, cps=28, cls="m", weight=400, uid="ty", glow=True):
    """Typewriter reveal: a clip rect grows in character steps, then holds.
    Returns (svg, seconds_until_done). Use a unique uid per call."""
    n = max(1, len(s))
    cw = text_width(s, size, cls) / n
    dur = n / cps
    vals = ";".join(f"{cw*i:.1f}" for i in range(n + 1))
    clip = (f'<clipPath id="{uid}"><rect x="{x}" y="{y-size}" width="0" height="{size*1.4}">'
            f'<animate attributeName="width" values="{vals}" dur="{dur:.2f}s" begin="{begin:.2f}s" fill="freeze" calcMode="discrete"/></rect></clipPath>')
    body = t(x, y, s, size, fill, cls, weight, extra=f'clip-path="url(#{uid})"' + (' filter="url(#glow)"' if glow else ""))
    return clip + body, begin + dur


def prompt(x, y, cmd, size=20, color=DIM, cmd_color=TEXT):
    """A shell prompt line: '$ ' in dim phosphor + the command."""
    return t(x, y, "$ ", size, color, weight=700) + t(x + mono_width("$ ", size), y, cmd, size, cmd_color)


def title_row(label, sub, accent=PHOS, x=40, y=112, w=1200):
    """Section heading inside a plate: '$ cd ~/sub' prompt, then the label in Archivo Black.
    Occupies about y-40 .. y+14; start content from y+40."""
    return (t(x, y - 44, "$ cd ~/" + sub, 18, DIM, weight=700)
            + t(x, y, label, 40, TEXT, "h"))


def diamond(x, y, s, fill):
    return f'<path d="M{x} {y-s} l{s} {s} l{-s} {s} l{-s} {-s}z" fill="{fill}"/>'


def chevron(x, y, s, color=PHOS, w=2.4):
    """'>' drawn as a path (fonts have no arrows)."""
    return f'<path d="M{x} {y-s} l{s} {s} l{-s} {s}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="square"/>'


def check(x, y, s, color=PHOS, w=2.6):
    return f'<path d="M{x} {y} l{s*0.38} {s*0.38} l{s*0.62} {-s*0.75}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="square"/>'


def emblem(cx, cy, size, fill=PHOS, uid="emb", spin=40, glow=True):
    """The owner's emblem (assets/emblem.png luminance mask) in one flat colour, slowly turning."""
    png = base64.b64encode((ASSETS / "emblem.png").read_bytes()).decode()
    h = size / 2
    rot = (f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" '
           f'dur="{spin}s" repeatCount="indefinite"/>' if spin else "")
    flt = ' filter="url(#glow)"' if glow else ""
    return (f'<mask id="{uid}" maskUnits="userSpaceOnUse" x="{cx-h}" y="{cy-h}" width="{size}" height="{size}">'
            f'<image href="data:image/png;base64,{png}" x="{cx-h}" y="{cy-h}" width="{size}" height="{size}"/></mask>'
            f'<g{flt}><rect x="{cx-h}" y="{cy-h}" width="{size}" height="{size}" fill="{fill}" mask="url(#{uid})"/>{rot}</g>')


def sparks(*a, **k):  # no sparks in this style
    return ""
