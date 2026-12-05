"""Quote interludes: a heraldic ribbon with a motto, the quote in italic serif,
and its source. All quotes are public domain (classical or pre-1929)."""
from theme import (ASSETS, BG, PANEL, PANEL2, LINE, TEXT, STEEL, MUTED, EMERALD, CYAN, VIOLET, GOLD, ROSE,
                   svg, t, defs, flourish, medallion, text_width, load_data)

QUOTES = [
    ("scientia", "SCIENTIA POTENTIA EST", "Knowledge itself is power.",
     "Francis Bacon · Meditationes Sacrae, 1597", EMERALD),
    ("aspera", "PER ASPERA AD ASTRA", "Through hardship, to the stars.",
     "Latin motto", VIOLET),
    ("impossible", "NIHIL IMPOSSIBILE", "Impossible is a word to be found only in the dictionary of fools.",
     "attributed to Napoleon Bonaparte", GOLD),
    ("audentes", "AUDENTES FORTUNA IUVAT", "Fortune favours the bold.",
     "Virgil · Aeneid, Book X", ROSE),
    ("crown", "VOX POPULI", "Uneasy lies the head that wears a crown.",
     "Shakespeare · Henry IV, Part 2", CYAN),
]


def ribbon(cx, cy, w, accent):
    """Heraldic banner: a gently arched band with folded swallowtail ends behind it."""
    h, sag, tail = 44, 8, 46
    x0, x1 = cx - w / 2, cx + w / 2
    band = (f"M{x0} {cy-h/2} Q{cx} {cy-h/2-sag} {x1} {cy-h/2} "
            f"L{x1} {cy+h/2} Q{cx} {cy+h/2-sag} {x0} {cy+h/2} Z")
    out = []
    for side in (-1, 1):
        ex = x0 if side < 0 else x1
        tx = ex + side * tail
        # tail behind the band, with a swallowtail notch
        out.append(f'<path d="M{ex - side*18} {cy-h/2+10} L{tx} {cy-h/2+10} L{tx - side*16} {cy+6} '
                   f'L{tx} {cy+h/2+10} L{ex - side*18} {cy+h/2+10} Z" fill="{PANEL2}" stroke="{accent}" stroke-opacity=".6"/>')
        # the fold
        out.append(f'<path d="M{ex} {cy+h/2} L{ex - side*18} {cy+h/2+10} L{ex - side*18} {cy+h/2} Z" fill="{accent}" opacity=".45"/>')
    out.append(f'<path d="{band}" fill="{PANEL}" stroke="{accent}" stroke-width="1.6"/>')
    out.append(f'<path d="{band}" fill="{accent}" opacity=".07"/>')
    # stitched inner edge
    out.append(f'<path d="M{x0+10} {cy-h/2+6} Q{cx} {cy-h/2-sag+6} {x1-10} {cy-h/2+6}" fill="none" stroke="{accent}" '
               f'stroke-opacity=".45" stroke-dasharray="3 4"/>')
    out.append(f'<path d="M{x0+10} {cy+h/2-6} Q{cx} {cy+h/2-sag-6} {x1-10} {cy+h/2-6}" fill="none" stroke="{accent}" '
               f'stroke-opacity=".45" stroke-dasharray="3 4"/>')
    return "".join(out)


def interlude(motto, line, source, accent):
    W, H = 1200, 200
    cx = W / 2
    mw = text_width(motto, 22, "d") + len(motto) * 3 + 90
    b = [defs(f'<radialGradient id="halo" cx=".5" cy=".4" r=".5"><stop offset="0" stop-color="{accent}" stop-opacity=".14"/>'
              f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'),
         f'<rect x="0" y="0" width="{W}" height="{H}" rx="24" fill="{BG}"/>',
         f'<ellipse cx="{cx}" cy="80" rx="420" ry="90" fill="url(#halo)"/>']
    b.append(flourish(cx, 54, 470, accent, gap=mw / 2 + 50))
    b.append(ribbon(cx, 54, mw, accent))
    b.append(t(cx, 62, motto, 22, TEXT, "d", 700, "middle", 'letter-spacing="3"'))
    # the quote fades in, then breathes softly
    b.append(f'<g opacity="0">{t(cx, 128, chr(8220) if False else line, 30, TEXT, "si", 500, "middle")}'
             f'<animate attributeName="opacity" from="0" to="1" dur="1.6s" begin=".3s" fill="freeze"/></g>')
    b.append(t(cx, 166, "— " + source, 17, accent, "si", 500, "middle", 'opacity=".9"'))
    for side in (-1, 1):
        b.append(medallion(cx + side * 520, 128, 20, accent, spin=30))
        b.append(f'<path d="M{cx + side*520} {120} l8 8 l-8 8 l-8 -8z" fill="{accent}" opacity=".8"/>')
    return svg(W, H, "".join(b), f"{line} — {source}")


def render(data):
    return {f"quotes/{slug}.svg": interlude(m, l, s, a) for slug, m, l, s, a in QUOTES}


if __name__ == "__main__":
    for path, s in render(load_data()).items():
        f = ASSETS / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s)
