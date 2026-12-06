"""Profile chrome, IRON x TERMINAL: header, ticker, nav plates, section strips, footer.

render(data) -> {relative asset path: svg text}
Run standalone from the profile dir:  PYTHONPATH=scripts python3 scripts/components/chrome.py
"""
from theme import (ASSETS, BG, PLATE, BAR, STEEL, TEXT, MUTED, DIM, PHOS, AMBER,
                   svg, t, defs, frame, plate, scanlines, cursor, typed, chevron,
                   emblem, text_width, mono_width, load_data)


def f1(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def after(begin, body):
    """Hide `body` until `begin` seconds, then show it (one-shot)."""
    return f'<g opacity="0"><set attributeName="opacity" to="1" begin="{begin:.2f}s" fill="freeze"/>{body}</g>'


# ── header ─────────────────────────────────────────────────────────────────
def header(data):
    W, H = 1200, 450
    X = 44
    b = [frame(W, H, PHOS, title="tty0 :: ~/titas-ghosh", tag="CLEARANCE: OPEN")]

    # $ whoami (typed, dim)
    s, t1 = typed(X, 86, "$ whoami", 24, DIM, begin=.3, cps=12, uid="tyW", weight=700)
    b.append(s)
    # name
    NS = 104
    b.append(t(X - 4, 194, "TITAS", NS, TEXT, "h"))
    b.append(t(X - 4, 292, "GHOSH", NS, PHOS, "h", extra='filter="url(#glow)"'))
    gx = X - 4 + text_width("GHOSH", NS, "h") + 20
    cap = NS * .688
    b.append(cursor(f1(gx), f1(292 - cap), 52, f1(cap), PHOS))
    # typed role lines
    lines = [("research intern @ samsung prism", TEXT, 346), ("building gapprobe.com", AMBER, 382),
             ("any stack. shipped. tested.", PHOS, 418)]
    beg = t1 + .4
    for i, (s_, col, y) in enumerate(lines):
        b.append(after(beg, chevron(X + 2, y - 8, 7, col, 2.6)))
        s, end = typed(X + 28, y, s_, 24, col, begin=beg, cps=26, uid=f"tyL{i}", glow=False)
        b.append(s)
        beg = end + .25

    # sigil well
    WS = 270
    wx, wy = 1188 - 96 - WS, 90
    wcx, wcy = wx + WS / 2, wy + WS / 2
    b.append(f'<rect x="{wx}" y="{wy}" width="{WS}" height="{WS}" fill="{BAR}" stroke="{PHOS}" stroke-width="3"/>')
    b.append(emblem(wcx, wcy, 214, PHOS, uid="emb", spin=60))
    b.append(t(f1(wcx), wy + WS + 32, "[ SIGIL.EXE ]", 18, STEEL, weight=700, anchor="middle"))

    b.append(scanlines(W, H))
    return svg(W, H, defs() + "".join(b),
               "Titas Ghosh — research intern @ Samsung PRISM, building gapprobe.com")


# ── ticker ─────────────────────────────────────────────────────────────────
TICKER = "ANY STACK // SHIPPED // TESTED // OPEN SOURCE // GAPPROBE.COM // LEARNS FAST, SHIPS FASTER // "


def ticker(data):
    W, H = 1200, 56
    size = 34
    pw = text_width(TICKER, size, "v")      # one phrase period (VT323 is monospaced)
    reps = int(W / pw) + 2
    speed = 55                               # px / s
    dur = pw / speed
    b = [f'<rect x="0" y="1.5" width="{W}" height="{H - 3}" fill="{BAR}"/>',
         f'<g clip-path="url(#tkClip)"><g>'
         f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-pw:.2f} 0" '
         f'dur="{dur:.2f}s" repeatCount="indefinite"/>'
         + t(8, 39, TICKER * reps, size, PHOS, "v", extra='filter="url(#glow)" style="font-kerning:none"')
         + "</g></g>",
         f'<line x1="0" y1="1.5" x2="{W}" y2="1.5" stroke="{STEEL}" stroke-width="3"/>',
         f'<line x1="0" y1="{H - 1.5}" x2="{W}" y2="{H - 1.5}" stroke="{STEEL}" stroke-width="3"/>',
         scanlines(W, H)]
    clip = f'<clipPath id="tkClip"><rect x="0" y="3" width="{W}" height="{H - 6}"/></clipPath>'
    return svg(W, H, defs(clip) + "".join(b), TICKER.replace(" // ", " · ").strip(" /"))


# ── nav plates ─────────────────────────────────────────────────────────────
NAV = [("about", "whoami"), ("oss", "open-source"), ("chronicle", "chronicle"),
       ("builds", "builds"), ("arsenal", "stack")]


def nav_tile(i, key, label):
    W, H = 210, 64
    sh = PHOS if i % 2 == 0 else AMBER
    pw, ph = W - 13, H - 13
    b = [plate(2, 2, pw, ph, sh, off=9),
         chevron(26, 2 + ph / 2, 7, sh, 2.8)]
    lx = 46
    b.append(t(f1(lx), f1(2 + ph / 2 + 7), label, 20, TEXT, weight=700))
    b.append(scanlines(W, H))
    return svg(W, H, defs() + "".join(b), f"Go to {label}")


# ── section strips ─────────────────────────────────────────────────────────
BARS = [("about", "cat ./whoami.txt"), ("builds", "ls ./builds")]


def title_bar(key, cmd):
    W, H = 1200, 90
    size = 26
    y = 54
    x = 36
    b = [f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" fill="{BAR}" stroke="{STEEL}" stroke-width="3"/>',
         t(x, y, "$", size, DIM, weight=700)]
    cx = x + mono_width("$ ", size)
    s, done = typed(cx, y, cmd, size, PHOS, begin=.4, cps=16, uid="tyB", weight=700)
    b.append(s)
    end = cx + mono_width(cmd, size) + 6
    b.append(after(done, cursor(f1(end), y - 21, 15, 26, PHOS)))
    rx = end + 44
    b.append(f'<line x1="{f1(rx)}" y1="{y - 9}" x2="{W - 36}" y2="{y - 9}" stroke="{STEEL}" stroke-width="3"/>')
    b.append(f'<rect x="{W - 42}" y="{y - 15}" width="12" height="12" fill="{STEEL}"/>')
    b.append(scanlines(W, H))
    return svg(W, H, defs() + "".join(b), f"$ {cmd}")


# ── footer ─────────────────────────────────────────────────────────────────
def footer(data):
    W, H = 1200, 150
    X = 40
    quote, who = "Knowledge itself is power.", "— Francis Bacon"
    b = [frame(W, H, AMBER),
         t(X, 44, "$", 20, DIM, weight=700), t(X + mono_width("$ ", 20), 44, "fortune", 20, DIM, weight=700),
         t(X, 84, quote, 24, TEXT, "mi")]
    qx = X + mono_width(quote + " ", 24)
    b.append(t(f1(qx), 84, who, 24, AMBER, weight=700))
    sync = f"auto-synced: {data.get('synced', '')}"
    b.append(t(X, 118, sync, 18, MUTED))
    b.append(cursor(f1(X + mono_width(sync + " ", 18)), 103, 10, 18, PHOS))
    b.append(scanlines(W, H))
    return svg(W, H, defs() + "".join(b), f"{quote} {who}")


# ── entry ──────────────────────────────────────────────────────────────────
def render(data):
    out = {"header.svg": header(data), "ticker.svg": ticker(data), "footer.svg": footer(data)}
    for i, (key, label) in enumerate(NAV):
        out[f"nav/{key}.svg"] = nav_tile(i, key, label)
    for key, cmd in BARS:
        out[f"bars/{key}.svg"] = title_bar(key, cmd)
    return out


if __name__ == "__main__":
    for rel, text in render(load_data()).items():
        p = ASSETS / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        print(f"{rel:24s} {len(text.encode()) / 1024:6.1f} KB")
