"""Terminal-flavoured graphics: an ornate neofetch card + a contribution heatmap.

render(data) -> {"neofetch.svg": ..., "heatmap.svg": ...}
Run standalone from the profile dir:  PYTHONPATH=scripts python3 scripts/components/terminal.py
"""
import datetime as dt
import math
import re
from xml.sax.saxutils import escape

from theme import (ASSETS, BG, CYAN, EMERALD, GOLD, LINE, MUTED, PANEL, PANEL2, ROSE, STEEL, TEXT,
                   VIOLET, defs, diamond, flourish, frame, load_data, medallion, mono_width, svg, t,
                   text_width, title_row)

W = 1200
CREATED = dt.date(2025, 1, 29)          # GitHub account creation
FONT_FILES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
              "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"]


# ── small helpers ──────────────────────────────────────────────────────────
def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, k):
    """k of colour a, (1-k) of colour b."""
    pa, pb = _hex(a), _hex(b)
    return "#" + "".join(f"{round(pa[i] * k + pb[i] * (1 - k)):02x}" for i in range(3))


def _num(v):
    if v is None:
        return "—"
    try:
        return f"{int(v):,}"
    except (TypeError, ValueError):
        return str(v)


def _fit(s, size, max_w):
    if mono_width(s, size) <= max_w:
        return s
    n = max(1, int(max_w / (size * 0.6)) - 3)
    return s[:n].rstrip() + "..."


def _roman(n):
    out = ""
    for v, s in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                 (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += s
            n -= v
    return out


def _synced_date(data):
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", str(data.get("synced") or ""))
    if m:
        try:
            return dt.date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            pass
    return dt.date.today()


def _uptime(today):
    if today < CREATED:
        return "0 days"
    months = (today.year - CREATED.year) * 12 + today.month - CREATED.month
    if today.day < CREATED.day:
        months -= 1
    y, mo = divmod(months, 12)
    ay, am = divmod(CREATED.month - 1 + months, 12)
    anchor = dt.date(CREATED.year + ay, am + 1, min(CREATED.day, 28))
    days = (today - anchor).days
    parts = []
    if y:
        parts.append(f"{y} year{'s' if y != 1 else ''}")
    if mo:
        parts.append(f"{mo} month{'s' if mo != 1 else ''}")
    if days or not parts:
        parts.append(f"{days} day{'s' if days != 1 else ''}")
    return ", ".join(parts)


def _fade(begin, dur=0.35):
    return (f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="{dur}s" '
            'fill="freeze"/>')


def _lozenge(x, y, s, fill, stroke=None, extra=""):
    st = f' stroke="{stroke}" stroke-width="1.2"' if stroke else ""
    return f'<path d="M{x} {y-s} L{x+s} {y} L{x} {y+s} L{x-s} {y}Z" fill="{fill}"{st} {extra}/>'


# ── ASCII heraldic emblem ──────────────────────────────────────────────────
ART_COLS, ART_ROWS, ART_FS = 62, 40, 12      # 12px mono: cell 7.2 x 12
RAMP = " .:-=+*#%@"


def _ascii_emblem():
    """Octagram (two interlocked squares) inside twin rings with a TG monogram,
    drawn with PIL from plain geometry, then sampled into an ASCII density ramp."""
    from PIL import Image, ImageDraw, ImageFont
    w = 1240
    h = int(w * ART_ROWS * ART_FS / (ART_COLS * ART_FS * 0.6))
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    R = min(w, h) / 2 - 8

    def ring(r, width, v):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=v, width=int(width))

    ring(R, 34, 255)
    ring(R - 70, 14, 200)
    for i in range(48):                                   # rune ticks between the rings
        a = i * 2 * math.pi / 48
        r1, r2 = R - 60, (R - 40 if i % 4 else R - 30)
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + r2 * math.cos(a), cy + r2 * math.sin(a)], fill=150, width=10)
    r = R - 84
    for off in (0, math.pi / 4):                          # two interlocked squares
        pts = [(cx + r * math.cos(off + k * math.pi / 2 + math.pi / 4),
                cy + r * math.sin(off + k * math.pi / 2 + math.pi / 4)) for k in range(4)]
        d.line(pts + [pts[0]], fill=230, width=34, joint="curve")
    ri = r * 0.64
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=0)
    ring(ri, 16, 190)
    font = None
    for p in FONT_FILES:
        try:
            font = ImageFont.truetype(p, int(ri * 1.05))
            break
        except OSError:
            continue
    if font is None:
        font = ImageFont.load_default()
    bb = d.textbbox((0, 0), "TG", font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), "TG", font=font, fill=255)

    sm = im.resize((ART_COLS, ART_ROWS), Image.BOX)
    return ["".join(RAMP[min(9, sm.getpixel((x, y)) * 10 // 256)] for x in range(ART_COLS))
            for y in range(ART_ROWS)]


# ── neofetch card ──────────────────────────────────────────────────────────
def _gh_stats(stats, year):
    """Six GitHub facts: four fixed, two picked so nothing weak or empty shows."""
    merged, total = stats.get("prs_merged"), stats.get("prs_total")
    prs = f"{_num(merged)} / {_num(total)}" if (merged is not None or total is not None) else None
    contrib = stats.get("contributions_last_year")
    base = [
        ("Repos", _num(stats.get("repos")) if stats.get("repos") is not None else None),
        ("Contributions", f"{_num(contrib)} (last year)|{_num(contrib)} (1y)" if contrib is not None else None),
        ("PRs merged", prs),
        ("Upstreams", _num(stats.get("orgs")) if stats.get("orgs") is not None else None),
    ]
    extras = []
    if stats.get("commits_year") is not None:
        extras.append((f"Commits {year}", _num(stats["commits_year"])))
    for key, label in (("stars", "Stars"), ("followers", "Followers")):
        v = stats.get(key)
        if isinstance(v, int) and v >= 10:
            extras.append((label, _num(v)))
    langs = stats.get("languages") or {}
    try:
        tot = sum(float(v) for v in langs.values())
        if tot > 0:
            name, b = max(langs.items(), key=lambda kv: float(kv[1]))
            extras.append(("Top language", f"{name} ({round(100 * float(b) / tot)}%)"))
    except (TypeError, ValueError):
        pass
    if stats.get("prs_open") is not None:
        extras.append(("Open PRs", _num(stats["prs_open"])))
    for key, label in (("stars", "Stars"), ("followers", "Followers")):
        if stats.get(key) is not None and all(lab != label for lab, _ in extras):
            extras.append((label, _num(stats[key])))
    rows = [(k, v if v is not None else "—") for k, v in base]
    rows += extras[:6 - len(rows)]
    while len(rows) < 6:
        rows.append(("", ""))
    return rows[:6]


def neofetch(data):
    stats = data.get("stats") or {}
    today = _synced_date(data)
    H = 664
    top = 62
    out = []

    # ornate window: chamfered frame, title band with a pointed cartouche
    out.append(frame(W, H, EMERALD))
    c = 20
    out.append(f'<path d="M{9+c} 9 H{W-9-c} L{W-9} {9+c} V{top} H9 V{9+c} Z" fill="{PANEL2}" opacity=".75"/>')
    out.append(f'<path d="M9 {top} H{W-9}" stroke="{LINE}" stroke-width="1.5"/>')
    out.append(f'<path d="M24 {top+5} H{W-24}" stroke="{EMERALD}" stroke-opacity=".18" stroke-width="1"/>')
    for x in (24, W - 24):
        out.append(_lozenge(x, top + 5, 3, EMERALD, extra='opacity=".6"'))
    title = "titas@lab: ~ — neofetch"
    tw = mono_width(title, 15)
    hx0, hx1, hy = W / 2 - tw / 2 - 34, W / 2 + tw / 2 + 34, 36
    out.append(f'<path d="M{hx0} {hy} L{hx0+16} {hy-16} H{hx1-16} L{hx1} {hy} L{hx1-16} {hy+16} H{hx0+16} Z" '
               f'fill="{BG}" stroke="{EMERALD}" stroke-opacity=".55" stroke-width="1.2"/>')
    out.append(_lozenge(hx0 + 12, hy, 3, EMERALD) + _lozenge(hx1 - 12, hy, 3, EMERALD))
    out.append(t(W / 2, hy + 5, title, 15, STEEL, anchor="middle"))
    out.append(f'<path d="M{hx0-80} {hy} H{hx0-8}" stroke="{EMERALD}" stroke-opacity=".3"/>'
               f'<path d="M{hx1+8} {hy} H{hx1+80}" stroke="{EMERALD}" stroke-opacity=".3"/>')
    for i, col in enumerate((ROSE, GOLD, EMERALD)):     # three jewels
        gx = 64 + i * 30
        out.append(f'<circle cx="{gx}" cy="{hy}" r="10.5" fill="none" stroke="{col}" stroke-opacity=".45"/>'
                   f'<circle cx="{gx}" cy="{hy}" r="6.5" fill="{col}"/>'
                   f'<circle cx="{gx-2}" cy="{hy-2.2}" r="1.8" fill="#fff" opacity=".55"/>')
    out.append(t(W - 56, hy + 6, f"est. {_roman(CREATED.year)}", 19, MUTED, "si", 500, "end"))
    out.append(f'<rect x="10" y="{top+1}" width="{W-20}" height="{H-top-12}" fill="url(#scan)" opacity=".5"/>')

    # first prompt, typed in
    py = 98
    pre = "titas@lab ~ $ "
    cmd = "neofetch"
    px = 48
    out.append(f'<text x="{px}" y="{py}" class="m" font-size="16" xml:space="preserve">'
               f'<tspan fill="{EMERALD}">titas@lab</tspan><tspan fill="{CYAN}"> ~ </tspan>'
               f'<tspan fill="{STEEL}">$ </tspan></text>')
    cx0, cw = px + mono_width(pre, 16), mono_width(cmd, 16)
    steps = ";".join(f"{mono_width(cmd[:k], 16):.1f}" for k in range(len(cmd) + 1))
    out.append(f'<clipPath id="typeclip"><rect x="{cx0}" y="{py-18}" width="{cw}" height="24">'
               f'<animate attributeName="width" values="{steps}" calcMode="discrete" dur="0.6s" '
               f'begin="0.2s" fill="freeze"/></rect></clipPath>')
    out.append(f'<g clip-path="url(#typeclip)">{t(cx0, py, cmd, 16, TEXT, weight=700)}</g>')

    # ASCII emblem (left)
    rows = _ascii_emblem()
    fs = lh = ART_FS
    ax, ay0 = 46, 122
    art_w, art_h = mono_width(rows[0], fs), lh * len(rows)
    art = []
    for i, row in enumerate(rows):
        if row.strip():
            art.append(f'<text x="{ax}" y="{ay0 + i*lh + 10}" class="m" font-size="{fs}" xml:space="preserve" '
                       f'opacity="0">{escape(row)}{_fade(0.9 + i*0.04, 0.3)}</text>')
    out.append(f'<g fill="url(#artg)"><g id="art">{"".join(art)}</g></g>')
    out.append('<g fill="url(#shine)" opacity="0">'
               '<animate attributeName="opacity" from="0" to="1" begin="3.2s" dur="1s" fill="freeze"/>'
               '<use href="#art" xlink:href="#art"/></g>')

    # ornamental vertical divider
    vx, vy0, vy1 = 522, 140, 590
    vm = (vy0 + vy1) / 2
    out.append(f'<path d="M{vx} {vy0} V{vm-16} M{vx} {vm+16} V{vy1}" stroke="url(#vdiv)" stroke-width="1.2"/>'
               + _lozenge(vx, vm, 9, BG, EMERALD) + f'<circle cx="{vx}" cy="{vm}" r="2.4" fill="{EMERALD}"/>'
               + _lozenge(vx, vm - 26, 3, EMERALD, extra='opacity=".7"') + _lozenge(vx, vm + 26, 3, EMERALD, extra='opacity=".7"'))

    # right column
    rx = 556
    rw = W - 44 - rx
    lines = []
    y = 154
    lines.append(f'<text x="{rx}" y="{y}" class="b" font-size="48">'
                 f'<tspan fill="{EMERALD}">titas</tspan><tspan fill="{STEEL}" font-size="38">@</tspan>'
                 f'<tspan fill="{CYAN}">ghosh</tspan></text>')
    hdr_w = (text_width("titas", 48, "b") + text_width("@", 38, "b") + text_width("ghosh", 48, "b"))
    lines.append(t(rx + hdr_w + 18, y - 4, "research intern · builder", 20, MUTED, "si", 500))
    y += 22
    lines.append(f"<g>{flourish(rx + rw / 2, y, rw / 2, EMERALD)}</g>")
    y += 34
    keys = [EMERALD, CYAN, VIOLET, GOLD, ROSE]

    def kv(x, yy, key, val, color, room):
        opts = val.split("|")
        rv = room - mono_width(key + ": ", 16)
        val = next((o for o in opts if mono_width(o, 16) <= rv), _fit(opts[-1], 16, rv))
        return (f'<text x="{x}" y="{yy}" class="m" font-size="16" xml:space="preserve">'
                f'<tspan fill="{color}" font-weight="700">{escape(key)}</tspan>'
                f'<tspan fill="{MUTED}">: </tspan><tspan fill="{TEXT}">{escape(val)}</tspan></text>')

    info = [
        ("Role", "Research Intern @ Samsung PRISM"),
        ("Previously", "Research Intern @ IIT Roorkee (SAFETRIP Lab)"),
        ("OS", "Arch Linux + Omarchy (Hyprland)"),
        ("Focus", "Simulation · Security · Systems · Open source"),
        ("Building", "GapProbe — gapprobe.com"),
        ("Languages", "Python, TypeScript, Java, C/C++, Dart, SQL"),
        ("Stack", "Next.js, React, Flutter, FastAPI, Supabase, GCP"),
        ("Uptime", _uptime(today)),
    ]
    for i, (k, v) in enumerate(info):
        lines.append(kv(rx, y, k, v, keys[i % 5], rw))
        y += 24
    y += 14
    # GitHub sub-header: lozenge + decorative caps + tapered rule
    gw = text_width("GitHub", 17, "d")
    lines.append(f'<g>{_lozenge(rx + 5, y - 6, 5, GOLD)}{t(rx + 18, y, "GitHub", 17, GOLD, "d", 700, extra="letter-spacing=\"1.5\"")}'
                 f'<path d="M{rx + 30 + gw} {y-7} L{rx + rw} {y-6} L{rx + 30 + gw} {y-5}Z" fill="url(#rule)"/></g>')
    y += 30
    colw = rw / 2
    for i, (k, v) in enumerate(_gh_stats(stats, data.get("year") or today.year)):
        if k:
            lines.append(kv(rx + (i % 2) * colw, y + (i // 2) * 24, k, v, keys[(i + 1) % 5], colw - 12))
    y += 3 * 24 + 14
    lines.append(kv(rx, y, "Contact", "in/titas-ghosh7 · titas.ghosh7@gmail.com", ROSE, rw))
    y += 36

    # colour lozenges (the neofetch palette row)
    blocks = [BG, ROSE, EMERALD, GOLD, CYAN, VIOLET, STEEL, TEXT]
    s = 13
    lines.append("<g>" + "".join(
        _lozenge(rx + s + i * (2 * s + 12), y, s, col, LINE if col == BG else None)
        + f'<path d="M{rx + s + i*(2*s+12)} {y-s+4} L{rx + s + i*(2*s+12) + s - 4} {y}" stroke="#fff" stroke-opacity=".25"/>'
        for i, col in enumerate(blocks)) + "</g>")
    y += 50

    # final prompt + blinking cursor
    cur_x = rx + mono_width(pre, 16) + 2
    lines.append(f'<g><text x="{rx}" y="{y}" class="m" font-size="16" xml:space="preserve">'
                 f'<tspan fill="{EMERALD}">titas@lab</tspan><tspan fill="{CYAN}"> ~ </tspan>'
                 f'<tspan fill="{STEEL}">$ </tspan></text>'
                 f'<rect x="{cur_x}" y="{y-15}" width="10" height="19" fill="{EMERALD}">'
                 f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.06s" repeatCount="indefinite"/>'
                 f'</rect></g>')

    begin = 1.0                                          # boot sequence: lines appear in order
    for ln in lines:
        i = ln.index(">")
        ln = ln[:i] + ' opacity="0"' + ln[i:]
        close = ln.rindex("</")
        out.append(ln[:close] + _fade(begin) + ln[close:])
        begin += 0.13

    assert y + 30 <= H, y
    body = defs(
        f'<linearGradient id="artg" gradientUnits="userSpaceOnUse" x1="0" y1="{ay0}" x2="0" y2="{ay0+art_h}">'
        f'<stop offset="0" stop-color="{VIOLET}"/><stop offset=".36" stop-color="{CYAN}"/>'
        f'<stop offset=".7" stop-color="{EMERALD}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>',
        f'<linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="{ax-160}" y1="{ay0}" x2="{ax}" y2="{ay0+120}">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="0 -120;{art_w+300} {art_h}" '
        'dur="5.5s" repeatCount="indefinite"/></linearGradient>',
        f'<linearGradient id="vdiv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{EMERALD}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{EMERALD}" stop-opacity=".55"/><stop offset="1" stop-color="{EMERALD}" stop-opacity="0"/></linearGradient>',
        f'<linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity=".7"/>'
        f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>',
        '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="{PANEL2}" opacity=".35"/></pattern>',
    ) + "".join(out)
    return svg(W, H, body, "Titas Ghosh — neofetch-style terminal card")


# ── heatmap ────────────────────────────────────────────────────────────────
def _parse(d):
    try:
        return dt.date.fromisoformat(str(d)[:10])
    except ValueError:
        return None


def _fmt(d, year=False):
    s = f"{d.strftime('%b')} {d.day}"
    return f"{s}, {d.year}" if year else s


def _streaks(cal):
    best = (0, None, None)
    run, start, prev = 0, None, None
    for d, c in cal:
        if c > 0 and prev is not None and run and (d - prev).days == 1:
            run += 1
        elif c > 0:
            run, start = 1, d
        else:
            run = 0
        if run > best[0]:
            best = (run, start, d)
        prev = d
    cur, cur_start, cur_end = 0, None, None
    items = list(cal)
    if items and items[-1][1] == 0:                 # today not yet counted: streak may end yesterday
        items = items[:-1]
    last = None
    for d, c in reversed(items):
        if c <= 0 or (last is not None and (last - d).days != 1):
            break
        cur += 1
        cur_start = d
        cur_end = cur_end or d
        last = d
    return best, (cur, cur_start, cur_end)


def _glyph(kind, cx, cy, col):
    """Small heraldic charges for the metric medallions."""
    if kind == "star":       # eight-point star
        pts = []
        for k in range(16):
            r = 11 if k % 2 == 0 else 4.5
            a = math.pi * k / 8 - math.pi / 2
            pts.append(f"{cx + r*math.cos(a):.1f} {cy + r*math.sin(a):.1f}")
        return f'<path d="M{" L".join(pts)}Z" fill="{col}"/>'
    if kind == "chain":      # three linked lozenges
        return "".join(_lozenge(cx + dx, cy, 4.6, "none", col) for dx in (-7, 0, 7))
    if kind == "flame":
        return (f'<path d="M{cx} {cy-12} C{cx+9} {cy-3} {cx+9} {cy+4} {cx+6} {cy+8} C{cx+3} {cy+12} {cx-3} {cy+12} '
                f'{cx-6} {cy+8} C{cx-9} {cy+3} {cx-6} {cy-3} {cx-3} {cy-1} C{cx-3} {cy-6} {cx-1} {cy-9} {cx} {cy-12}Z" fill="{col}"/>'
                f'<path d="M{cx} {cy+1} C{cx+4} {cy+4} {cx+3} {cy+9} {cx} {cy+9} C{cx-3} {cy+9} {cx-4} {cy+5} {cx} {cy+1}Z" fill="{BG}"/>')
    # crown
    return (f'<path d="M{cx-11} {cy+7} L{cx-12} {cy-6} L{cx-5} {cy} L{cx} {cy-9} L{cx+5} {cy} L{cx+12} {cy-6} '
            f'L{cx+11} {cy+7}Z" fill="{col}"/>'
            f'<circle cx="{cx-12}" cy="{cy-8}" r="2" fill="{col}"/><circle cx="{cx}" cy="{cy-11}" r="2" fill="{col}"/>'
            f'<circle cx="{cx+12}" cy="{cy-8}" r="2" fill="{col}"/>')


def heatmap(data):
    raw = data.get("calendar") or []
    cal = []
    for item in raw:
        try:
            d = _parse(item[0])
            c = int(item[1] or 0)
        except (TypeError, ValueError, IndexError):
            continue
        if d:
            cal.append((d, max(0, c)))
    cal.sort()
    if not cal:                                     # no data yet: draw an empty year
        end = _synced_date(data)
        cal = [(end - dt.timedelta(days=370 - i), 0) for i in range(371)]
    stats = data.get("stats") or {}
    total = stats.get("contributions_last_year")
    if total is None:
        total = sum(c for _, c in cal[-365:])
    H = 452
    out = [frame(W, H, CYAN)]
    out.append(title_row("ACTIVITY", f"{_num(total)} contributions in the last year", CYAN))

    nz = sorted(c for _, c in cal if c > 0)

    def q(p):
        return nz[min(len(nz) - 1, int(p * len(nz)))] if nz else 1
    th = [q(.25), q(.5), q(.8)]
    scale = [_mix(LINE, PANEL2, .9), _mix(VIOLET, PANEL2, .7), CYAN, EMERALD, GOLD]
    radius = [2.6, 5.2, 6.2, 7.0, 7.6]

    def level(c):
        if c <= 0:
            return 0
        return 1 if c <= th[0] else 2 if c <= th[1] else 3 if c <= th[2] else 4

    # grid geometry
    first = cal[0][0]
    off = (first.weekday() + 1) % 7                 # Sunday = row 0
    ncols = max(1, math.ceil((off + len(cal)) / 7))
    label_w = 52
    pitch = min(19.5, (W - 100 - label_w) / ncols)
    gw = (ncols - 1) * pitch
    gx = round((W - (gw + label_w)) / 2 + label_w, 1)   # centre of first column
    gy = 150                                             # centre of first row
    gh = 6 * pitch

    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(t(gx - 20, gy + r * pitch + 5, name, 17, MUTED, "si", 500, "end"))

    last_m, last_x = None, -99
    for col in range(ncols):
        idx = max(0, col * 7 - off)
        if idx >= len(cal):
            break
        d = cal[idx][0]
        if d.month != last_m:
            x = gx + col * pitch - 6
            if not (col == 0 and d.day > 7) and x - last_x > 40:
                out.append(t(x, gy - 22, d.strftime("%b"), 14, STEEL, "d", 700, extra='letter-spacing=".5"'))
                last_x = x
            last_m = d.month

    cells = []
    for i, (d, c) in enumerate(cal):
        col, row = divmod(off + i, 7)
        x, y = gx + col * pitch, gy + row * pitch
        lv = level(c)
        wave = min(69, col + 2 * row)
        if lv == 4:   # peak days: a lozenge, like a set jewel
            s = radius[4] + 1.4
            cells.append(f'<path class="c w{wave}" d="M{x:.1f} {y-s:.1f}l{s:.1f} {s:.1f}l{-s:.1f} {s:.1f}l{-s:.1f} {-s:.1f}z" fill="{scale[4]}"/>')
        else:
            cells.append(f'<circle class="c w{wave}" cx="{x:.1f}" cy="{y:.1f}" r="{radius[lv]}" fill="{scale[lv]}"/>')
    out.append('<g>' + "".join(cells) + '</g>')
    nwave, span = 70, 2.2
    wave_css = "".join(f".w{i}{{animation-delay:{0.25 + i*span/nwave:.2f}s}}" for i in range(nwave))

    # legend under the grid, right-aligned
    ly = gy + gh + 28
    lx = gx + gw + 8
    lg = [t(lx, ly + 5, "more", 16, MUTED, "si", 500, "end")]
    lx -= text_width("more", 16, "si") + 16
    for i in range(4, -1, -1):
        if i == 4:
            lg.append(_lozenge(lx, ly, radius[4] + 1.4, scale[4]))
        else:
            lg.append(f'<circle cx="{lx}" cy="{ly}" r="{radius[i]}" fill="{scale[i]}"/>')
        lx -= 20
    lg.append(t(lx + 4, ly + 5, "less", 16, MUTED, "si", 500, "end"))
    out.append("".join(lg))
    out.append(t(gx - 8, ly + 5, f"{_fmt(cal[0][0], True)} — {_fmt(cal[-1][0], True)}", 16, MUTED, "si", 500))

    # looping light beam over the grid
    bw = 120
    out.append(f'<clipPath id="gridclip"><rect x="{gx-12}" y="{gy-12}" width="{gw+24}" height="{gh+24}"/></clipPath>')
    out.append(f'<g clip-path="url(#gridclip)"><rect x="{gx-12-bw}" y="{gy-12}" width="{bw}" height="{gh+24}" '
               f'fill="url(#beam)" opacity="0">'
               f'<animate attributeName="opacity" from="0" to="1" begin="2.8s" dur="0.6s" fill="freeze"/>'
               f'<animateTransform attributeName="transform" type="translate" values="0 0;{gw+24+bw} 0" '
               f'dur="6s" begin="2.8s" repeatCount="indefinite"/></rect></g>')

    # metric medallions
    best, cur = _streaks(cal)
    busiest = max(cal, key=lambda x: (x[1], x[0]))
    plural = lambda n, w: f"{w}{'' if n == 1 else 's'}"
    metrics = [
        ("TOTAL", _num(total), plural(total or 0, "contribution"), "in the past year", CYAN, "star"),
        ("LONGEST STREAK", str(best[0]), plural(best[0], "day") + " in a row",
         f"{_fmt(best[1])} – {_fmt(best[2])}" if best[0] else "the first is yet to come", EMERALD, "chain"),
        ("CURRENT STREAK", str(cur[0]), plural(cur[0], "day") + " running",
         (f"{_fmt(cur[1])} – {_fmt(cur[2])}" if cur[0] > 1 else f"since {_fmt(cur[1])}") if cur[0]
         else "a new one starts today", VIOLET, "flame"),
        ("BUSIEST DAY", str(busiest[1]), plural(busiest[1], "contribution"),
         _fmt(busiest[0], True) if busiest[1] else "still waiting", GOLD, "crown"),
    ]
    my = ly + 70
    slot = (W - 80) / 4
    mr = 42
    for i, (label, val, line1, line2, col, glyph) in enumerate(metrics):
        x0 = 40 + i * slot
        mcx = x0 + 22 + mr
        g = [medallion(mcx, my, mr, col, spin=40 + i * 7)]
        size = min(26, 50 / max(text_width(val, 1, "d"), 0.01))
        g.append(t(mcx, my + size * 0.36, val, round(size, 1), col, "s", 600, "middle"))
        tx = mcx + mr + 16
        room = x0 + slot - tx - 6
        g.append(f'<g>{_glyph(glyph, tx + 11, my - 20, col)}</g>')
        g.append(t(tx + 30, my - 14, label, 14, TEXT, "d", 700, extra='letter-spacing=".5"')
                 if text_width(label, 14, "d") + 30 <= room else
                 t(tx + 30, my - 14, label, 12.5, TEXT, "d", 700))
        g.append(t(tx, my + 13, line1, 19, STEEL, "si", 500))
        if text_width(line2, 18, "si") > room:
            line2 = ""
        g.append(t(tx, my + 36, line2, 18, MUTED, "si", 500))
        out.append(f'<g opacity="0">{_fade(2.4 + i*0.15, 0.5)}{"".join(g)}</g>')

    css = (".c{transform-box:fill-box;transform-origin:center;opacity:0;"
           "animation:pop .55s cubic-bezier(.2,.9,.3,1.3) both}"
           "@keyframes pop{0%{opacity:0;transform:scale(.2)}100%{opacity:1;transform:scale(1)}}" + wave_css)
    body = defs(
        '<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{CYAN}" stop-opacity=".2"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>') + "".join(out)
    return svg(W, H, body, f"Contribution activity — {_num(total)} contributions in the last year", css)


def render(data):
    return {"neofetch.svg": neofetch(data), "heatmap.svg": heatmap(data)}


if __name__ == "__main__":
    for name, text in render(load_data()).items():
        (ASSETS / name).write_text(text)
        print(f"wrote assets/{name} ({len(text)//1024} KB)")
