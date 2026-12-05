"""Profile chrome: header, nav tiles, section title bars, footer.

Old-world archive look: blackletter name, decorative caps, italic serif asides,
heraldic shields, pointed cartouches, medallions and filigree.

render(data) -> {relative asset path: svg text}
Run standalone from the profile dir:  PYTHONPATH=scripts python3 scripts/components/chrome.py
"""
import math

from theme import (ASSETS, BG, PANEL, PANEL2, LINE, TEXT, STEEL, MUTED, EMERALD, CYAN,
                   VIOLET, GOLD, ROSE, SECTION, svg, t, defs, frame, diamond, sparks, curl,
                   flourish, text_width, mono_width, load_data)


# ── helpers ────────────────────────────────────────────────────────────────
def f1(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def spin(cx, cy, dur, reverse=False):
    a, b = (360, 0) if reverse else (0, 360)
    return (f'<animateTransform attributeName="transform" type="rotate" from="{a} {cx} {cy}" '
            f'to="{b} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/>')


def lin_grad(gid, stops, x1="0", y1="0", x2="1", y2="0", extra=""):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{op}"' if op is not None else "") + "/>"
                for o, c, op in stops)
    return f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {extra}>{s}</linearGradient>'


def lozenge(x, y, s, fill="none", stroke=None, sw=1.4, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return (f'<path d="M{f1(x)} {f1(y - s)}L{f1(x + s)} {f1(y)}L{f1(x)} {f1(y + s)}L{f1(x - s)} {f1(y)}Z" '
            f'fill="{fill}"{st} {extra}/>')


def cartouche(x0, x1, cy, h, tip):
    """Plaque with pointed (lozenge) ends — the non-boxy house plate."""
    y0, y1 = cy - h / 2, cy + h / 2
    return (f"M{f1(x0)} {f1(cy)}L{f1(x0 + tip)} {f1(y0)}H{f1(x1 - tip)}L{f1(x1)} {f1(cy)}"
            f"L{f1(x1 - tip)} {f1(y1)}H{f1(x0 + tip)}Z")


def octagram(cx, cy, r):
    def sq(rot):
        pts = [polar(cx, cy, r, rot + 45 + 90 * k) for k in range(4)]
        return "M" + "L".join(f"{f1(x)} {f1(y)}" for x, y in pts) + "Z"
    return sq(0) + sq(45)


def mini_seal(cx, cy, r, acc, uid, dur=14):
    """Small animated medallion: ticked ring (ccw), octagram (cw), pulsing core."""
    ticks = "".join(f"M{f1(polar(cx, cy, r - 4, a)[0])} {f1(polar(cx, cy, r - 4, a)[1])}"
                    f"L{f1(polar(cx, cy, r, a)[0])} {f1(polar(cx, cy, r, a)[1])}" for a in range(0, 360, 20))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r + 7}" fill="url(#{uid})"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r + 1}" fill="{BG}" stroke="{acc}" stroke-opacity=".55" stroke-width="1.2"/>'
            f'<g><path d="{ticks}" stroke="{acc}" stroke-width="1.4" stroke-linecap="round"/>{spin(cx, cy, dur * 2, True)}</g>'
            f'<g><path d="{octagram(cx, cy, r * .62)}" fill="none" stroke="{acc}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'{spin(cx, cy, dur)}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="2.6" fill="{acc}"><animate attributeName="r" values="2;3.6;2" dur="2.4s" '
            f'repeatCount="indefinite"/></circle>')


def glow_grad(uid, acc, op=.35):
    return (f'<radialGradient id="{uid}"><stop offset="0" stop-color="{acc}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient>')


# ── header ─────────────────────────────────────────────────────────────────
ROLES = ["Research Intern @ Samsung PRISM",
         "Open-source contributor · ControlCore · CHAOSS",
         "Building GapProbe — gapprobe.com",
         "Simulation · Security · Systems"]


NOKERN = 'style="font-kerning:none"'


def _typewriter(x, y, size, cls="si"):
    """Cycle ROLES with a glyph-by-glyph reveal + a thin quill cursor. The first frame and the
    end of the loop both show role 0 fully written, so the cycle is seamless."""
    pw = [[text_width(r[:n], size, cls) for n in range(len(r) + 1)] for r in ROLES]
    TYPE, ERASE, HOLD, GAP = 0.055, 0.016, 3.0, 0.35
    ev = [(0.0, 0, len(ROLES[0]))]
    tm = HOLD
    order = [0, 1, 2, 3, 0]
    for k in range(len(order) - 1):
        cur, nxt = order[k], order[k + 1]
        for n in range(len(ROLES[cur]) - 1, -1, -1):
            tm += ERASE; ev.append((tm, cur, n))
        tm += GAP
        for n in range(1, len(ROLES[nxt]) + 1):
            ev.append((tm, nxt, n)); tm += TYPE
        if k < len(order) - 2:
            tm += HOLD
    total = tm
    kt = ";".join(f"{e[0] / total:.4f}" for e in ev)
    anim = f'keyTimes="{kt}" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete"'
    clips, out = [], []
    for i, role in enumerate(ROLES):
        vals = ";".join(f1(pw[i][e[2]] + (2 if e[2] else 0) if e[1] == i else 0) for e in ev)
        w0 = pw[0][-1] + 2 if i == 0 else 0
        clips.append(f'<clipPath id="tw{i}"><rect x="{x}" y="{y - size}" width="{f1(w0)}" height="{size * 1.5}">'
                     f'<animate attributeName="width" values="{vals}" {anim}/></rect></clipPath>')
        out.append(f'<g clip-path="url(#tw{i})">'
                   + t(x, y, role, size, TEXT, cls, 500, extra=NOKERN) + '</g>')
    cx_vals = ";".join(f1(x + pw[e[1]][e[2]] + 4) for e in ev)
    cx0 = x + pw[0][-1] + 4
    out.append(f'<g><rect x="{f1(cx0)}" y="{f1(y - size * .72)}" width="2.4" height="{f1(size * .9)}" rx="1" fill="{EMERALD}">'
               f'<animate attributeName="x" values="{cx_vals}" {anim}/>'
               f'<animate attributeName="opacity" values="1;1;.1;.1" keyTimes="0;.55;.6;1" dur="1.1s" repeatCount="indefinite"/></rect></g>')
    return "".join(clips), "".join(out)


# ── rune glyphs (drawn as paths, never font glyphs) ────────────────────────
_RUNE_PARTS = ["M0 -5L3 -2", "M0 -5L-3 -2", "M0 0L3 -3", "M0 0L-3 3", "M0 -1L3 2", "M0 1L-3 -2",
               "M0 -5L3 -2L0 1", "M3 5L0 2", "M-3 5L0 2", "M-2 -1H2"]
_RUNE_FREE = ["M-3 -5L3 5M3 -5L-3 5", "M-3 5L0 -5L3 5", "M-3 -5L0 5L3 -5", "M-3 -5V5M-3 0L3 -5M-3 0L3 5",
              "M0 -5L3 0L0 5L-3 0Z", "M-3 -5V5M3 -5V5M-3 0H3"]


def rune(rnd):
    """Original runic-looking glyph in a 6x10 cell centred on (0,0)."""
    if rnd.random() < .25:
        return rnd.choice(_RUNE_FREE)
    return "M0 -5V5" + "".join(rnd.sample(_RUNE_PARTS, rnd.choice((1, 1, 2))))


def rune_ring(cx, cy, r, n, seed, scale=1.0, runs=(4, 8)):
    """Glyphs around a circle in short runs separated by small gaps (with a lozenge)."""
    import random
    rnd = random.Random(seed)
    step = 360 / n
    out, i = [], 0
    while i < n:
        run = rnd.randint(*runs)
        for j in range(run):
            if i + j >= n:
                break
            a = (i + j) * step
            x, y = polar(cx, cy, r, a)
            out.append(f'<path transform="translate({f1(x)} {f1(y)}) rotate({f1(a + 90)}) scale({scale})" d="{rune(rnd)}"/>')
        i += run
        if i < n:
            x, y = polar(cx, cy, r, i * step)
            out.append(f'<path transform="translate({f1(x)} {f1(y)}) rotate({f1(i * step + 90)})" d="M0 -2L2 0L0 2L-2 0Z" fill="currentColor" stroke="none"/>')
            i += 1
    return "".join(out)


def _star(rv, rh, waist):
    """Four-pointed star centred at 0,0: long vertical points, shorter horizontal ones."""
    w = [polar(0, 0, waist, a) for a in (-45, 45, 135, 225)]
    pts = [(0, -rv), w[0], (rh, 0), w[1], (0, rv), w[2], (-rh, 0), w[3]]
    return "M" + "L".join(f"{f1(x)} {f1(y)}" for x, y in pts) + "Z"


def _seal(cx, cy):
    """Original occult-geometry seal: four-pointed star, square-diamond, interlaced knot,
    inside tick / script / inner rings. Drawn around the origin, then translated. Returns (defs, body)."""
    d, b = [], []
    # halo
    b.append(f'<circle cx="0" cy="0" r="200" fill="url(#sealHalo)"/>')
    # outer tick ring (cyan, cw)
    ticks = []
    for i in range(144):
        a = i * 2.5
        r1, r2 = (175, 187) if i % 6 == 0 else (179, 185)
        x1, y1 = polar(0, 0, r1, a); x2, y2 = polar(0, 0, r2, a)
        ticks.append(f"M{f1(x1)} {f1(y1)}L{f1(x2)} {f1(y2)}")
    b.append(f'<g><circle r="190" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-width="1"/>'
             f'<circle r="172" fill="none" stroke="{CYAN}" stroke-opacity=".45" stroke-width="1.1"/>'
             f'<path d="{"".join(ticks)}" stroke="{CYAN}" stroke-width="1.1" stroke-linecap="round" opacity=".75"/>'
             + "".join(lozenge(*polar(0, 0, 172, a), 3.2, BG, GOLD, 1.2) for a in range(0, 360, 30))
             + spin(0, 0, 180) + "</g>")
    # script ring (violet runes, ccw)
    b.append(f'<g><circle r="149" fill="none" stroke="{VIOLET}" stroke-opacity=".4" stroke-width="1"/>'
             f'<g color="{VIOLET}" fill="none" stroke="{VIOLET}" stroke-width="1.1" stroke-linecap="round" '
             f'stroke-linejoin="round" opacity=".9">{rune_ring(0, 0, 160.5, 92, 5)}</g>'
             + spin(0, 0, 150, True) + "</g>")
    # thin inner ring (emerald, cw)
    b.append(f'<g><circle r="139" fill="none" stroke="{EMERALD}" stroke-opacity=".55" stroke-width="1" stroke-dasharray="1 5"/>'
             f'<circle r="133" fill="none" stroke="{EMERALD}" stroke-opacity=".25" stroke-width="1"/>'
             + spin(0, 0, 90) + "</g>")
    # the owner's emblem (assets/emblem.png, a luminance mask) cast in molten metal, turning slowly
    import base64 as _b64
    png = _b64.b64encode((ASSETS / "emblem.png").read_bytes()).decode()
    R = 122
    d.append(f'<mask id="emb" maskUnits="userSpaceOnUse" x="{-R}" y="{-R}" width="{2*R}" height="{2*R}">'
             f'<image href="data:image/png;base64,{png}" x="{-R}" y="{-R}" width="{2*R}" height="{2*R}"/></mask>')
    d.append('<linearGradient id="embMetal" gradientUnits="userSpaceOnUse" x1="0" y1="-122" x2="0" y2="122">' + "".join(
        f'<stop offset="{o}" stop-color="{g}"><animate attributeName="stop-color" values="{g};{e};{g}" '
        f'dur="11s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/></stop>'
        for o, g, e in [(0, "#fff3cf", "#e6fff2"), (.42, "#f2c45a", "#5ff0b0"), (.58, "#c8952e", "#22b874"), (1, "#7a5316", "#0b5c3a")])
        + '</linearGradient>')
    d.append('<linearGradient id="embSheen" gradientUnits="userSpaceOnUse" x1="-260" y1="-60" x2="-120" y2="60">'
             '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".8"/>'
             '<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
             '<animateTransform attributeName="gradientTransform" type="translate" values="0 0;420 0;420 0" keyTimes="0;.4;1" '
             'dur="7s" repeatCount="indefinite"/></linearGradient>')
    d.append('<filter id="embGlow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>')
    b.append(f'<circle r="128" fill="{BG}" fill-opacity=".55"/>')
    emb = (f'<g filter="url(#embGlow)" opacity=".55"><rect x="{-R}" y="{-R}" width="{2*R}" height="{2*R}" fill="{EMERALD}" mask="url(#emb)"/>'
           f'<animate attributeName="opacity" values=".3;.75;.3" dur="5s" repeatCount="indefinite"/></g>'
           f'<rect x="{-R}" y="{-R}" width="{2*R}" height="{2*R}" fill="url(#embMetal)" mask="url(#emb)"/>'
           f'<rect x="{-R}" y="{-R}" width="{2*R}" height="{2*R}" fill="url(#embSheen)" mask="url(#emb)"/>')
    b.append(f'<g>{emb}<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="60s" repeatCount="indefinite"/></g>')
    d.append(f'<radialGradient id="sealHalo"><stop offset=".45" stop-color="{EMERALD}" stop-opacity=".0"/>'
             f'<stop offset=".8" stop-color="{EMERALD}" stop-opacity=".10"/><stop offset="1" stop-color="{EMERALD}" stop-opacity="0"/></radialGradient>')
    d.append(f'<radialGradient id="starFill" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="190">'
             f'<stop offset="0" stop-color="{GOLD}" stop-opacity=".16"/><stop offset=".6" stop-color="{GOLD}" stop-opacity=".05"/>'
             f'<stop offset="1" stop-color="{GOLD}" stop-opacity=".02"/></radialGradient>')
    return "".join(d), f'<g transform="translate({cx} {cy})">{"".join(b)}</g>'


def _chip(x, cy, label, c):
    """Lozenge-ended chip with decorative caps. Returns (svg, width)."""
    size, ls = 13, 2
    tw = text_width(label, size, "d") + ls * (len(label) - 1)
    w = tw + 50
    h = 30
    s = [f'<path d="{cartouche(x, x + w, cy, h, 13)}" fill="{c}" fill-opacity=".08" stroke="{c}" stroke-opacity=".7" stroke-width="1.3"/>',
         f'<path d="{cartouche(x + 4, x + w - 4, cy, h - 8, 10)}" fill="none" stroke="{c}" stroke-opacity=".22" stroke-width="1"/>',
         lozenge(x, cy, 4, c), lozenge(x + w, cy, 4, c),
         t(f1(x + w / 2), f1(cy + 4.6), label, size, c, "d", 700, "middle", f'letter-spacing="{ls}"')]
    return "".join(s), w


def header(data):
    W, H = 1200, 420
    X = 72
    name = "Titas Ghosh"
    NS = 92
    name_w = text_width(name, NS, "b")
    span = 900  # gradient period for the sliding aurora
    aur_stops = [(0, EMERALD, None), (.22, CYAN, None), (.4, EMERALD, None), (.6, GOLD, None),
                 (.78, VIOLET, None), (1, EMERALD, None)]
    seal_cx, seal_cy = 962, 210
    dd = [
        f'<clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26"/></clipPath>',
        f'<pattern id="lattice" width="44" height="44" patternUnits="userSpaceOnUse">'
        f'<path d="M22 0L44 22L22 44L0 22Z" fill="none" stroke="{LINE}" stroke-width="1"/>'
        f'<circle cx="22" cy="0" r="1.4" fill="{LINE}"/><circle cx="0" cy="22" r="1.4" fill="{LINE}"/></pattern>',
        lin_grad("latFade", [(0, "#fff", .75), (.55, "#fff", .3), (1, "#fff", .05)], x2="0", y2="1"),
        f'<mask id="latMask"><rect width="{W}" height="{H}" fill="url(#latFade)"/></mask>',
        '<filter id="blob" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="55"/></filter>',
        # molten metal: each stop breathes between antique gold and emerald jade (no rainbow)
        '<linearGradient id="aurName" x1="0" y1="0" x2="0" y2="1">' + "".join(
            f'<stop offset="{o}" stop-color="{g}"><animate attributeName="stop-color" values="{g};{e};{g}" '
            f'dur="11s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/></stop>'
            for o, g, e in [(0, "#fff3cf", "#e6fff2"), (.42, "#f2c45a", "#5ff0b0"), (.58, "#c8952e", "#22b874"), (1, "#7a5316", "#0b5c3a")])
        + '</linearGradient>',
        # a narrow beam of light that sweeps across the name, then rests
        f'<linearGradient id="nameSheen" gradientUnits="userSpaceOnUse" x1="{X-260}" y1="0" x2="{X-60}" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;{round(name_w)+420} 0;{round(name_w)+420} 0" '
        'keyTimes="0;.45;1" dur="6.5s" repeatCount="indefinite"/></linearGradient>',
        lin_grad("aur", aur_stops),
    ]
    clips, typing = _typewriter(X + 26, 262, 27)
    seal_defs, seal = _seal(seal_cx, seal_cy)
    dd += [clips, seal_defs]

    b = [frame(W, H, EMERALD)]
    blobs = [(240, 90, 180, EMERALD, .17, "60 30;-40 50;60 30", 26),
             (640, 340, 190, EMERALD, .10, "-50 -20;40 -50;-50 -20", 31),
             (980, 120, 170, CYAN, .12, "-30 40;40 -10;-30 40", 23),
             (470, 220, 120, GOLD, .06, "40 -30;-60 20;40 -30", 37),
             (820, 360, 150, VIOLET, .10, "-20 -40;30 10;-20 -40", 29)]
    bl = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{o}">'
                 f'<animateTransform attributeName="transform" type="translate" values="{v}" dur="{du}s" '
                 f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" keyTimes="0;.5;1"/></circle>'
                 for x, y, r, c, o, v, du in blobs)
    b.append(f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#lattice)" mask="url(#latMask)" opacity=".6"/>'
             f'<g filter="url(#blob)">{bl}</g>{sparks(W, H, 40, 7)}</g>')

    # ── left column
    ncx = X + name_w / 2
    kick = "FROM THE ARCHIVE OF"
    kw = text_width(kick, 14, "d") + 5 * (len(kick) - 1)
    b.append(t(f1(ncx), 84, kick, 14, EMERALD, "d", 700, "middle", 'letter-spacing="5"'))
    for sgn in (-1, 1):
        x0 = ncx + sgn * (kw / 2 + 16)
        b.append(lozenge(x0, 79, 3.5, GOLD))
        b.append(f'<path d="M{f1(x0 + sgn * 9)} 79H{f1(x0 + sgn * 70)}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1"/>')
    b.append(t(X, 178, name, NS, "url(#aurName)", "b", 700, extra='filter="url(#glow2)" opacity=".4"'))
    b.append(t(X, 178, name, NS, "url(#aurName)", "b", 700))
    b.append(t(X, 178, name, NS, "url(#nameSheen)", "b", 700))
    b.append(flourish(round(ncx), 210, round(name_w / 2 + 40), EMERALD))
    # role line with a small lozenge marker
    b.append(lozenge(X + 7, 253, 5, "none", EMERALD, 1.6) + lozenge(X + 7, 253, 1.8, EMERALD))
    b.append(typing)
    # chips
    cx = X
    for label, c in [("SIMULATION", CYAN), ("SECURITY", ROSE), ("SYSTEMS", VIOLET), ("OPEN SOURCE", EMERALD)]:
        s, w = _chip(cx, 308, label, c)
        b.append(s); cx += w + 14
    # status line (terminal-ish: mono)
    sy = 368
    b.append(f'<circle cx="{X + 5}" cy="{sy - 5}" r="4.5" fill="{EMERALD}"><animate attributeName="opacity" '
             f'values="1;.3;1" dur="2s" repeatCount="indefinite"/></circle>')
    status = [("STATUS", "online"), ("HANDLE", "@" + data.get("login", "Titas-Ghosh")),
              ("SYNC", str(data.get("synced", "")).split(" ")[0])]
    sx = X + 20
    for i, (k, v) in enumerate(status):
        if i:
            b.append(lozenge(sx + 4, sy - 5, 3, LINE)); sx += 18
        b.append(t(sx, sy, k, 14, MUTED, weight=700, extra='letter-spacing="1.5"'))
        sx += mono_width(k, 14) + 1.5 * len(k) + 8
        b.append(t(sx, sy, v, 14, STEEL))
        sx += mono_width(v, 14) + 14
    b.append(seal)
    return svg(W, H, defs(*dd) + "".join(b), "Titas Ghosh — research intern, open-source contributor, builder")


# ── nav tiles (heraldic shield + pointed pennant) ──────────────────────────
ICONS = {
    "about": '<path d="M4 7l5 5-5 5M12 18H20"/>',
    "oss": ('<circle cx="6" cy="5" r="2.6"/><circle cx="6" cy="19" r="2.6"/><circle cx="18" cy="12" r="2.6"/>'
            '<path d="M6 7.6V16.4M6 7.6C6 12 10 12 15.4 12"/>'),
    "chronicle": ('<path d="M5 2.5H19M5 21.5H19M7 2.5C7 8.5 12 9.5 12 12S7 15.5 7 21.5M17 2.5C17 8.5 12 9.5 12 12S17 15.5 17 21.5"/>'
                  '<path d="M9.5 19.5L12 16.5L14.5 19.5Z" fill="CURRENT"/>'),
    "builds": '<path d="M12 2L21 7V17L12 22L3 17V7Z"/><path d="M3 7L12 12L21 7M12 12V22"/>',
    "arsenal": ('<path d="M5 19L17 7M19 19L7 7"/><path d="M15 5L19 9M9 5L5 9"/><path d="M4 18l2 2M20 18l-2 2"/>'),
    "council": ('<path d="M3 21.5H21"/><rect x="4.5" y="12" width="3.6" height="7"/>'
                '<rect x="10.2" y="5" width="3.6" height="14"/><rect x="15.9" y="9" width="3.6" height="10"/>'),
}
NAV = [("about", "WHOAMI", CYAN), ("oss", "OPEN SOURCE", EMERALD), ("chronicle", "CHRONICLE", VIOLET),
       ("builds", "BUILDS", GOLD), ("arsenal", "ARSENAL", ROSE), ("council", "COUNCIL", None)]
NAV_W, NAV_H = 200, 70


def _shield(x, y, w, h):
    """Heater shield: gently dipped top, straight flanks, curved sides to a point."""
    m = x + w / 2
    return (f"M{f1(x)} {f1(y + 4)}Q{f1(m)} {f1(y - 2)} {f1(x + w)} {f1(y + 4)}V{f1(y + h * .45)}"
            f"C{f1(x + w)} {f1(y + h * .75)} {f1(m + w * .2)} {f1(y + h * .92)} {f1(m)} {f1(y + h)}"
            f"C{f1(m - w * .2)} {f1(y + h * .92)} {f1(x)} {f1(y + h * .75)} {f1(x)} {f1(y + h * .45)}Z")


def nav_tile(i, key, label, accent):
    W, H = NAV_W, NAV_H
    dd = [lin_grad("band", [(0, PANEL2, None), (1, BG, None)], x2="0", y2="1"),
          lin_grad("shf", [(0, PANEL2, None), (1, PANEL, None)], x2="0", y2="1"),
          lin_grad("sweep", [(0, "#fff", 0), (.5, "#fff", .16), (1, "#fff", 0)])]
    if accent is None:  # council: violet -> rose
        dd.append(lin_grad("acc", [(0, VIOLET, None), (1, ROSE, None)], x1="0", y1="0", x2="1", y2="1"))
        paint, solid, tipc = "url(#acc)", VIOLET, ROSE
    else:
        paint = solid = tipc = accent
    beg = f"{i * 0.4:.1f}s"
    cy = H / 2
    bx0, bx1 = 40, W - 4
    band = cartouche(bx0, bx1, cy, 32, 14)
    sx, sy, sw, sh = 6, 5, 46, 60
    icon = ICONS[key].replace("CURRENT", solid)
    lx = (sx + sw + bx1 - 12) / 2
    dd.append(f'<clipPath id="bandClip"><path d="{band}"/></clipPath>')
    b = [
        # pennant band
        f'<path d="{band}" fill="url(#band)" stroke="{solid}" stroke-opacity=".55" stroke-width="1.3"/>',
        f'<path d="{cartouche(bx0 + 4, bx1 - 4, cy, 24, 10)}" fill="none" stroke="{solid}" stroke-opacity=".18" stroke-width="1"/>',
        f'<g clip-path="url(#bandClip)"><rect x="-60" y="0" width="60" height="{H}" fill="url(#sweep)">'
        f'<animate attributeName="x" values="-60;{W + 10};{W + 10}" keyTimes="0;.45;1" dur="4.8s" begin="{beg}" repeatCount="indefinite"/></rect></g>',
        lozenge(bx1, cy, 4, tipc, extra=""),
        f'<circle cx="{bx1}" cy="{cy}" r="7" fill="{tipc}" opacity=".0"><animate attributeName="opacity" values="0;.35;0" '
        f'keyTimes="0;.3;1" dur="4.8s" begin="{beg}" repeatCount="indefinite"/></circle>',
        t(f1(lx), f1(cy + 5.4), label, 15, TEXT, "d", 700, "middle", f'letter-spacing="{.2 if len(label) > 9 else .8}"'),
        # shield
        f'<path d="{_shield(sx, sy, sw, sh)}" fill="url(#shf)" stroke="{paint}" stroke-width="1.8" stroke-linejoin="round"/>',
        f'<path d="{_shield(sx + 4.5, sy + 4.5, sw - 9, sh - 10)}" fill="{solid}" fill-opacity=".08" stroke="{solid}" '
        f'stroke-opacity=".35" stroke-width="1">'
        f'<animate attributeName="stroke-opacity" values=".25;.8;.25" keyTimes="0;.3;1" dur="4.8s" begin="{beg}" repeatCount="indefinite"/></path>',
        f'<g transform="translate({sx + sw / 2 - 10.5} {sy + 14}) scale(.875)" fill="none" stroke="{paint}" stroke-width="2.2" '
        f'stroke-linecap="round" stroke-linejoin="round">{icon}</g>',
        lozenge(sx + sw / 2, sy + 2, 2.6, GOLD),
    ]
    return svg(W, H, defs(*dd) + "".join(b), f"Go to {label.title()}")


# ── section title bars (ornamental dividers) ───────────────────────────────
BARS = [("about", "WHOAMI", "boot sequence"),
        ("oss", "OPEN SOURCE", "merged into other people's code"),
        ("chronicle", "CHRONICLE", "where I've been deployed"),
        ("builds", "BUILDS", "things I made"),
        ("arsenal", "ARSENAL", "tools I reach for"),
        ("stats", "TELEMETRY", "live, re-synced daily"),
        ("council", "THE COUNCIL", "you decide what I build next")]


def _arm(cx, cy, x_from, x_to, acc, sid, draw_dur=1.4):
    """One side of the divider from the medallion outward: tapered rule that draws itself,
    filigree curls, end lozenge, then a light pulse travelling outward on loop."""
    sgn = 1 if x_to > x_from else -1
    L = abs(x_to - x_from)
    o = [f'<path d="M{f1(x_from)} {cy}H{f1(x_to)}" stroke="url(#{sid})" stroke-width="2" '
         f'stroke-dasharray="{f1(L)}" stroke-dashoffset="{f1(L)}"><animate attributeName="stroke-dashoffset" '
         f'from="{f1(L)}" to="0" dur="{draw_dur}s" begin=".2s" fill="freeze" calcMode="spline" keyTimes="0;1" '
         f'keySplines=".2 .7 .3 1"/></path>',
         f'<path d="M{f1(x_from)} {cy - 5}H{f1(x_from + sgn * L * .45)}" stroke="{acc}" stroke-opacity=".3" stroke-width="1"/>',
         f'<path d="M{f1(x_from)} {cy + 5}H{f1(x_from + sgn * L * .45)}" stroke="{acc}" stroke-opacity=".3" stroke-width="1"/>',
         curl(f1(x_from + sgn * 6), cy - 5, sgn, -1, acc, .55, .8),
         curl(f1(x_from + sgn * 6), cy + 5, sgn, 1, acc, .55, .8),
         lozenge(x_from + sgn * L * .45, cy, 3, acc),
         lozenge(x_to + sgn * 6, cy, 5, "none", acc, 1.3) + lozenge(x_to + sgn * 6, cy, 1.8, acc),
         f'<g opacity="0"><set attributeName="opacity" to="1" begin="{draw_dur + .2:.1f}s"/>'
         f'<rect x="-50" y="{cy - 1.5}" width="100" height="3" rx="1.5" fill="url(#pulse)"/>'
         f'<circle cx="0" cy="{cy}" r="2.6" fill="#fff" filter="url(#glow)"/>'
         f'<animateTransform attributeName="transform" type="translate" values="{f1(x_from)} 0;{f1(x_to)} 0" dur="4s" '
         f'begin="{draw_dur + .2:.1f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines=".5 0 .5 1"/>'
         f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.8;1" dur="4s" begin="{draw_dur + .2:.1f}s" '
         f'repeatCount="indefinite"/></g>']
    return "".join(o)


def title_bar(key, label, sub):
    W, H = 1200, 110
    acc = SECTION.get(key, CYAN)
    cx, cy = W / 2, 55
    LS, SZ = 5, 30
    tw = text_width(label, SZ, "d") + LS * (len(label) - 1)
    sw = text_width(sub, 21, "si")
    half = max(tw, sw) / 2 + 58
    x0, x1 = cx - half, cx + half
    mr = 17
    dd = [lin_grad("pulse", [(0, "#fff", 0), (.5, "#fff", .9), (1, "#fff", 0)]),
          lin_grad("armL", [(0, acc, .05), (1, acc, 1)], x1="60", x2=f1(x0 - mr - 8), extra='gradientUnits="userSpaceOnUse"'),
          lin_grad("armR", [(0, acc, 1), (1, acc, .05)], x1=f1(x1 + mr + 8), x2=str(W - 60), extra='gradientUnits="userSpaceOnUse"'),
          lin_grad("plate", [(0, PANEL2, None), (1, BG, None)], x2="0", y2="1"),
          glow_grad("mg", acc)]
    b = [
        _arm(cx, cy, x0 - mr - 10, 62, acc, "armL"),
        _arm(cx, cy, x1 + mr + 10, W - 62, acc, "armR"),
        f'<path d="{cartouche(x0, x1, cy, 92, 30)}" fill="url(#plate)" stroke="{acc}" stroke-opacity=".6" stroke-width="1.4"/>',
        f'<path d="{cartouche(x0 + 7, x1 - 7, cy, 78, 25)}" fill="none" stroke="{acc}" stroke-opacity=".2" stroke-width="1"/>',
        lozenge(cx, cy - 46, 4, acc), lozenge(cx, cy + 46, 4, acc),
        mini_seal(x0, cy, mr, acc, "mg"), mini_seal(x1, cy, mr, acc, "mg", 16),
        t(cx, cy + 3, label, SZ, TEXT, "d", 700, "middle", f'letter-spacing="{LS}"'),
        t(cx, cy + 30, sub, 21, STEEL, "si", 500, "middle"),
    ]
    return svg(W, H, defs(*dd) + "".join(b), f"{label.title()} — {sub}")


# ── footer ─────────────────────────────────────────────────────────────────
def footer(data):
    W, H = 1200, 150
    cx, cy = W / 2, 75
    x0, x1 = 170, W - 170
    quote = "Plans are proven in CI, not in prophecy"
    dd = [lin_grad("plate", [(0, PANEL2, None), (1, BG, None)], x2="0", y2="1"),
          lin_grad("rl", [(0, EMERALD, 0), (1, EMERALD, 1)]),
          lin_grad("rr", [(0, EMERALD, 1), (1, EMERALD, 0)]),
          lin_grad("qg", [(0, STEEL, None), (.5, TEXT, None), (1, STEEL, None)]),
          f'<clipPath id="fplate"><path d="{cartouche(x0, x1, cy, 130, 44)}"/></clipPath>',
          glow_grad("mgL", CYAN), glow_grad("mgR", VIOLET)]
    b = [
        # outer arms
        f'<rect x="30" y="{cy - 1}" width="{x0 - 30 - 26}" height="2" fill="url(#rl)"/>',
        f'<rect x="{x1 + 26}" y="{cy - 1}" width="{W - 30 - x1 - 26}" height="2" fill="url(#rr)"/>',
        lozenge(40, cy, 4, "none", EMERALD, 1.2), lozenge(W - 40, cy, 4, "none", EMERALD, 1.2),
        # plate
        f'<path d="{cartouche(x0, x1, cy, 130, 44)}" fill="url(#plate)" stroke="{EMERALD}" stroke-opacity=".5" stroke-width="1.4"/>',
        f'<path d="{cartouche(x0 + 8, x1 - 8, cy, 114, 38)}" fill="none" stroke="{EMERALD}" stroke-opacity=".18" stroke-width="1"/>',
        f'<g clip-path="url(#fplate)">{sparks(W, H, 18, 11)}</g>',
        mini_seal(x0, cy, 18, CYAN, "mgL"), mini_seal(x1, cy, 18, VIOLET, "mgR", 16),
        flourish(cx, 34, 210, GOLD),
        t(cx, 85, quote, 30, "url(#qg)", "si", 500, "middle", 'letter-spacing=".5"'),
        t(cx, 118, f"auto-synced: {data.get('synced', '')}", 14, MUTED, anchor="middle"),
    ]
    return svg(W, H, defs(*dd) + "".join(b), quote)


# ── watcher (arcane eye, ASCII-textured) ───────────────────────────────────
def _mix(c1, c2, k):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(a, b))


def _arched_plate(x0, x1, cy, h, tip, cx, arch_w, arch_h, inset=0):
    """Plate with pointed ends and an ogee (onion) arch rising from the middle of its top edge."""
    x0, x1, h, tip = x0 + inset, x1 - inset, h - 2 * inset, tip - inset * .3
    top, bot = cy - h / 2 + arch_h, cy + h / 2
    aw = arch_w - inset * .5
    ap = top - arch_h + inset * .9
    return (f"M{f1(x0)} {f1(cy)}L{f1(x0 + tip)} {f1(top)}H{f1(cx - aw)}"
            f"C{f1(cx - aw * .45)} {f1(top)} {f1(cx - aw * .2)} {f1(ap + (top - ap) * .45)} {f1(cx)} {f1(ap)}"
            f"C{f1(cx + aw * .2)} {f1(ap + (top - ap) * .45)} {f1(cx + aw * .45)} {f1(top)} {f1(cx + aw)} {f1(top)}"
            f"H{f1(x1 - tip)}L{f1(x1)} {f1(cy)}L{f1(x1 - tip)} {f1(bot)}H{f1(x0 + tip)}Z")


def watcher(data):
    import random
    W, H = 1200, 244
    cx, cy = 600, 114          # eye centre
    EW, EH, EHL = 205, 56, 50  # half-width, upper and lower lid heights
    IR = 48                    # iris radius
    FS = 9                     # ascii font size
    CW, RH = FS * .6, 9.0      # cell width / row height
    rnd = random.Random(42)
    ramp = " .:-=+*#%@"

    def yup(x):
        return -EH * (1 - (x / EW) ** 2)

    def ylo(x):
        return EHL * (1 - (x / EW) ** 2)

    ncol = int(EW / CW) + 1
    nrow_up, nrow_lo = int(EH / RH) + 1, int(EHL / RH) + 1

    # sclera: density falls off toward the lids and corners
    buckets = {}
    for r in range(-nrow_up, nrow_lo + 1):
        y = r * RH
        for c in range(-ncol, ncol + 1):
            x = c * CW
            if abs(x) >= EW or not (yup(x) + 2 < y < ylo(x) - 2):
                continue
            u = x / EW
            v = y / (-yup(x) if y < 0 else ylo(x))
            s = min(1.0, math.sqrt(u * u * .85 + v * v))
            lvl = (1 - s) ** .8 * 7.2 + rnd.uniform(-.8, .8)
            idx = max(1, min(8, int(lvl)))
            if idx <= 2:
                col, op = MUTED, .75
            elif idx <= 4:
                col, op = STEEL, .7
            else:
                col, op = TEXT, .75
            if s > .78:
                col, op = EMERALD, .6
            buckets.setdefault((y, col, op), {})[c] = ramp[idx]
    sclera = []
    for (y, col, op), chars in sorted(buckets.items()):
        i0, i1 = min(chars), max(chars)
        sclera.append(f'<text x="{f1(i0 * CW - CW / 2)}" y="{f1(y + FS * .35)}" fill="{col}" fill-opacity="{op}" '
                      f'class="m" font-size="{FS}" xml:space="preserve">{"".join(chars.get(i, " ") for i in range(i0, i1 + 1))}</text>')

    # iris: radial fibre characters, emerald (inner) to gold (outer); pupil drawn as a shape
    ib = {}
    for r in range(-int(IR / RH) - 1, int(IR / RH) + 2):
        y = r * RH
        for c in range(-int(IR / CW) - 1, int(IR / CW) + 2):
            x = c * CW
            rr = math.hypot(x, y) / IR
            if rr > 1 or (x / 11) ** 2 + (y / 24) ** 2 < 1:
                continue
            if rr > .88:
                ch, col, op = rnd.choice("@#%"), _mix(GOLD, "#8a6a1e", .3), .95
            else:
                a = (math.degrees(math.atan2(y, x)) + 180) % 180
                ch = "-" if a < 22.5 or a >= 157.5 else ("\\" if a < 67.5 else ("|" if a < 112.5 else "/"))
                if .46 < rr < .58:
                    ch = rnd.choice("*o*+")
                k = min(1, max(0, (rr - .5) / .36))
                col, op = _mix(EMERALD, GOLD, round(k * 4) / 4), .95
            ib.setdefault((y, col, op), {})[c] = ch
    from xml.sax.saxutils import escape as esc
    iris = []
    for (y, col, op), chars in sorted(ib.items()):
        i0, i1 = min(chars), max(chars)
        iris.append(f'<text x="{f1(i0 * CW - CW / 2)}" y="{f1(y + FS * .35)}" fill="{col}" fill-opacity="{op}" '
                    f'class="m" font-size="{FS}" font-weight="700" xml:space="preserve">'
                    f'{esc("".join(chars.get(i, " ") for i in range(i0, i1 + 1)))}</text>')

    lid_up = f"M{-EW} 0Q0 {-2 * EH} {EW} 0"
    lid_lo = f"M{EW} 0Q0 {2 * EHL} {-EW} 0"
    eye_path = f"M{-EW} 0Q0 {-2 * EH} {EW} 0Q0 {2 * EHL} {-EW} 0Z"

    px0, px1, pcy, ph = 190, 1010, 123, 234
    plate = _arched_plate(px0, px1, pcy, ph, 64, cx, 130, 24)
    dd = [f'<clipPath id="eyeClip"><path d="{eye_path}"/></clipPath>',
          f'<clipPath id="wplate"><path d="{plate}"/></clipPath>',
          lin_grad("plate", [(0, PANEL2, None), (1, BG, None)], x2="0", y2="1"),
          lin_grad("pulse", [(0, "#fff", 0), (.5, "#fff", .9), (1, "#fff", 0)]),
          lin_grad("armL", [(0, EMERALD, .0), (1, EMERALD, .9)], x1="40", x2=str(px0 - 14), extra='gradientUnits="userSpaceOnUse"'),
          lin_grad("armR", [(0, EMERALD, .9), (1, EMERALD, 0)], x1=str(px1 + 14), x2=str(W - 40), extra='gradientUnits="userSpaceOnUse"'),
          f'<radialGradient id="irisGlow"><stop offset="0" stop-color="{EMERALD}" stop-opacity=".55"/>'
          f'<stop offset=".7" stop-color="{EMERALD}" stop-opacity=".12"/><stop offset="1" stop-color="{GOLD}" stop-opacity=".0"/></radialGradient>',
          f'<radialGradient id="rayFade" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="104">'
          f'<stop offset=".8" stop-color="{GOLD}" stop-opacity=".9"/><stop offset="1" stop-color="{GOLD}" stop-opacity=".1"/></radialGradient>',
          '<filter id="eyeBlur" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="14"/></filter>']

    b = []
    # filigree arms out to the edges (draw in once, then a pulse runs outward)
    b.append(_arm(cx, pcy, px0 - 14, 46, EMERALD, "armL"))
    b.append(_arm(cx, pcy, px1 + 14, W - 46, EMERALD, "armR"))
    # plate
    b.append(f'<path d="{plate}" fill="url(#plate)" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.4"/>')
    b.append(f'<path d="{_arched_plate(px0, px1, pcy, ph, 64, cx, 130, 24, 8)}" fill="none" stroke="{EMERALD}" stroke-opacity=".2" stroke-width="1"/>')
    b.append(lozenge(cx, pcy - ph / 2 + 1, 4, GOLD))
    b.append(lozenge(px0, pcy, 4.5, GOLD) + lozenge(px1, pcy, 4.5, GOLD))
    for sgn in (-1, 1):  # small scroll pairs inside the plate tips
        x = cx + sgn * 320
        b.append(curl(f1(x), pcy - 6, sgn, -1, GOLD, .6, .55) + curl(f1(x), pcy + 6, sgn, 1, GOLD, .6, .55))
        b.append(f'<path d="M{f1(cx + sgn * 232)} {pcy - 6}H{f1(x)}M{f1(cx + sgn * 232)} {pcy + 6}H{f1(x)}" '
                 f'stroke="{GOLD}" stroke-opacity=".25" stroke-width="1"/>')
    b.append(f'<g clip-path="url(#wplate)">{sparks(W, H, 16, 31, [EMERALD, GOLD, CYAN])}</g>')
    # sunburst rays (pulse) + rune ring (rotating), all behind the eye
    rays = []
    for k in range(72):
        a = k * 5
        below = math.sin(math.radians(a)) > 0
        L = (15 if k % 2 == 0 else 8) * (.45 if below else 1)
        x1, y1 = polar(cx, cy, 88, a); x2, y2 = polar(cx, cy, 88 + L, a)
        rays.append(f"M{f1(x1)} {f1(y1)}L{f1(x2)} {f1(y2)}")
    b.append(f'<path d="{"".join(rays)}" stroke="url(#rayFade)" stroke-width="1.3" stroke-linecap="round">'
             f'<animate attributeName="opacity" values=".55;1;.55" dur="5s" repeatCount="indefinite"/></path>')
    b.append(f'<g><circle cx="{cx}" cy="{cy}" r="82" fill="{BG}" stroke="{VIOLET}" stroke-opacity=".45" stroke-width="1"/>'
             f'<circle cx="{cx}" cy="{cy}" r="66" fill="none" stroke="{VIOLET}" stroke-opacity=".35" stroke-width="1"/>'
             f'<g color="{VIOLET}" fill="none" stroke="{VIOLET}" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round" '
             f'opacity=".85">{rune_ring(cx, cy, 74, 50, 9, .95, (3, 6))}</g>{spin(cx, cy, 80, True)}</g>')
    # soft glow behind the eye (pulses)
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{EW - 10}" ry="{EH}" fill="{EMERALD}" filter="url(#eyeBlur)" opacity=".18">'
             f'<animate attributeName="opacity" values=".12;.32;.12" dur="5s" repeatCount="indefinite"/></ellipse>')
    # upper-lid crease (static)
    b.append(f'<path d="M{cx - EW * .82} {cy - 10}Q{cx} {cy - 2 * EH - 34} {cx + EW * .82} {cy - 10}" fill="none" '
             f'stroke="{EMERALD}" stroke-opacity=".5" stroke-width="1.2"/>')
    b.append(lozenge(cx, cy - EH - 22, 3.5, EMERALD))
    # the eye: blinks (scaleY) around its centre; the iris drifts left / centre / right
    drift = ("0 0;0 0;-50 0;-50 0;0 0;0 0;50 0;50 0;0 0;0 0", "0;.08;.16;.32;.40;.50;.58;.74;.82;1")
    ease = ";".join([".45 0 .55 1"] * 9)
    eye = [f'<path d="{eye_path}" fill="{BG}"/>',
           f'<g clip-path="url(#eyeClip)">{"".join(sclera)}'
           f'<g><animateTransform attributeName="transform" type="translate" values="{drift[0]}" keyTimes="{drift[1]}" '
           f'dur="16s" repeatCount="indefinite" calcMode="spline" keySplines="{ease}"/>'
           f'<circle r="{IR + 3}" fill="{BG}"/><circle r="{IR}" fill="url(#irisGlow)">'
           f'<animate attributeName="opacity" values=".6;1;.6" dur="5s" repeatCount="indefinite"/></circle>'
           f'{"".join(iris)}'
           f'<circle r="{IR + 1.5}" fill="none" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.2"/>'
           f'<ellipse rx="10" ry="23" fill="#010302" stroke="{EMERALD}" stroke-opacity=".75" stroke-width="1.2"/>'
           f'<ellipse rx="3" ry="15" fill="{EMERALD}" opacity=".12"/>'
           f'<circle cx="-14" cy="-16" r="3.2" fill="#fff" opacity=".8"/><circle cx="12" cy="13" r="1.6" fill="#fff" opacity=".45"/>'
           f'</g></g>',
           f'<path d="{lid_up}" fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-linecap="round"/>',
           f'<path d="{lid_lo}" fill="none" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.7" stroke-linecap="round"/>']
    b.append(f'<g transform="translate({cx} {cy})"><g>'
             f'<animateTransform attributeName="transform" type="scale" values="1 1;1 1;1 .04;1 1" '
             f'keyTimes="0;.964;.982;1" dur="7s" repeatCount="indefinite"/>{"".join(eye)}</g>'
             + lozenge(-EW - 9, 0, 4, GOLD) + lozenge(EW + 9, 0, 4, GOLD) + "</g>")
    # caption
    cap = "the archive is watching"
    cw = text_width(cap, 20, "si")
    b.append(t(cx, 229, cap, 20, STEEL, "si", 500, "middle"))
    for sgn in (-1, 1):
        x = cx + sgn * (cw / 2 + 16)
        b.append(lozenge(x, 223, 3, EMERALD))
        b.append(f'<path d="M{f1(x + sgn * 8)} 223H{f1(x + sgn * 48)}" stroke="{EMERALD}" stroke-opacity=".45" stroke-width="1"/>')
    return svg(W, H, defs(*dd) + "".join(b), "The archive is watching — an arcane eye scanning the page")


# ── entry ──────────────────────────────────────────────────────────────────
def render(data):
    out = {"header.svg": header(data), "footer.svg": footer(data)}
    for i, (key, label, acc) in enumerate(NAV):
        out[f"nav/{key}.svg"] = nav_tile(i, key, label, acc)
    for key, label, sub in BARS:
        out[f"bars/{key}.svg"] = title_bar(key, label, sub)
    return out


if __name__ == "__main__":
    for rel, text in render(load_data()).items():
        p = ASSETS / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        print(f"{rel:24s} {len(text.encode()) / 1024:6.1f} KB")
