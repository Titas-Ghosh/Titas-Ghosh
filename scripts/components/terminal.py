"""Terminal graphics (iron x terminal): neofetch card + contribution heatmap.

render(data) -> {"neofetch.svg": ..., "heatmap.svg": ...}
Run standalone from the profile dir:  PYTHONPATH=scripts python3 scripts/components/terminal.py
"""
import datetime as dt
import math
import re
from xml.sax.saxutils import escape

from theme import (AMBER, ASSETS, BAR, CYAN, DIM, MUTED, PHOS, RED, STEEL, TEXT, cursor, defs, frame,
                   load_data, mono_width, plate, scanlines, svg, t, text_width, title_row, typed)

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


# ── ASCII emblem: TG octagram in twin rings ────────────────────────────────
ART_COLS, ART_ROWS, ART_FS = 56, 36, 12      # 12px mono: cell 7.2 x 12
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


def _type_clip(uid, x, y, size, nchars, begin, cps=90, height=None):
    """clipPath that reveals a mono line character by character (once, freezes)."""
    n = max(1, nchars)
    cw = size * 0.6
    vals = ";".join(f"{cw*i:.1f}" for i in range(n + 1))
    hgt = height or size * 1.5
    return (f'<clipPath id="{uid}"><rect x="{x-2}" y="{y-size*1.05:.1f}" width="0" height="{hgt:.1f}">'
            f'<animate attributeName="width" values="{vals}" dur="{n/cps:.2f}s" begin="{begin:.2f}s" '
            f'fill="freeze" calcMode="discrete"/></rect></clipPath>'), begin + n / cps


# ── neofetch card ──────────────────────────────────────────────────────────
def neofetch(data):
    stats = data.get("stats") or {}
    today = _synced_date(data)
    out = []

    # typed command
    ty, t_end = typed(40, 88, "$ neofetch", 20, PHOS, begin=0.2, cps=18, weight=700, uid="ty_cmd")
    out.append(ty)

    # LEFT: ASCII emblem, one colour, row by row
    rows = _ascii_emblem()
    fs = lh = ART_FS
    ax, ay0 = 44, 152
    art = []
    for i, row in enumerate(rows):
        if row.strip():
            art.append(f'<text x="{ax}" y="{ay0 + i*lh + 10}" class="m" font-size="{fs}" xml:space="preserve" '
                       f'opacity="0">{escape(row)}<set attributeName="opacity" to="1" begin="{t_end + 0.1 + i*0.045:.2f}s"/></text>')
    out.append(f'<g fill="{PHOS}" filter="url(#glow)">{"".join(art)}</g>')

    # RIGHT: neofetch info
    rx = 488
    rw = W - 52 - rx
    fs2, lh2 = 18, 28
    lines = []                       # (svg, nchars, x, y, size)
    y = 140
    hdr = (f'<text x="{rx}" y="{y}" class="m" font-size="30" font-weight="700" filter="url(#glow)">'
           f'<tspan fill="{PHOS}">titas</tspan><tspan fill="{STEEL}">@</tspan><tspan fill="{AMBER}">ghosh</tspan></text>')
    lines.append((hdr, 11, rx, y, 30))
    y += 30
    lines.append((t(rx, y, "-" * 11, 30, DIM, weight=700), 11, rx, y, 30))
    y += 38

    def kv(x, yy, key, val, room):
        opts = val.split("|")
        rv = room - mono_width(key + ": ", fs2)
        val = next((o for o in opts if mono_width(o, fs2) <= rv), _fit(opts[-1], fs2, rv))
        return (f'<text x="{x}" y="{yy}" class="m" font-size="{fs2}" xml:space="preserve">'
                f'<tspan fill="{AMBER}" font-weight="700">{escape(key)}</tspan>'
                f'<tspan fill="{STEEL}">: </tspan><tspan fill="{TEXT}">{escape(val)}</tspan></text>'), len(key) + 2 + len(val)

    info = [
        ("Role", "Research Intern @ Samsung PRISM"),
        ("Previously", "Research Intern @ IIT Roorkee (SAFETRIP Lab)"),
        ("OS", "Arch Linux + Omarchy (Hyprland)"),
        ("Upstream", "concore · concore-editor · CHAOSS · conda"),
        ("Building", "GapProbe — gapprobe.com"),
        ("Languages", "Python, TypeScript, Java, C/C++, Dart, SQL"),
        ("Stack", "Next.js, React, Flutter, FastAPI, Supabase, GCP"),
        ("Uptime", _uptime(today)),
    ]
    for k, v in info:
        s, n = kv(rx, y, k, v, rw)
        lines.append((s, n, rx, y, fs2))
        y += lh2
    y += 14
    sub = "GitHub "
    lines.append((t(rx, y, sub + "-" * max(4, int((rw - mono_width(sub, fs2)) / (fs2 * 0.6)) - 1), fs2, DIM, weight=700)
                  .replace(f'>{sub}', f'><tspan fill="{PHOS}">{sub}</tspan>', 1), int(rw / (fs2 * 0.6)), rx, y, fs2))
    y += lh2 + 4
    colw = rw / 2
    stats_rows = _gh_stats(stats, data.get("year") or today.year)
    for r in range(3):
        yy = y + r * lh2
        for c in range(2):
            k, v = stats_rows[r * 2 + c]
            if k:
                s, n = kv(rx + c * colw, yy, k, v, colw - 14)
                lines.append((s, n, rx + c * colw, yy, fs2))
    y += 3 * lh2 + 10
    s, n = kv(rx, y, "Contact", "in/titas-ghosh7 · titas.ghosh7@gmail.com", rw)
    lines.append((s, n, rx, y, fs2))
    y += 22

    # classic colour row: 8 flat squares
    sq, gap = 30, 8
    blocks = [BAR, RED, PHOS, AMBER, CYAN, DIM, STEEL, TEXT]
    row = "".join(f'<rect x="{rx + i*(sq+gap)}" y="{y}" width="{sq}" height="{sq}" fill="{c}"'
                  + (f' stroke="{STEEL}" stroke-width="2"' if c == BAR else "") + "/>"
                  for i, c in enumerate(blocks))
    colour_y = y
    y += sq + 40

    # stagger the info lines: each one types in quickly, one after another
    begin = t_end + 0.2
    for i, (s, n, lx, yy, size) in enumerate(lines):
        clip, end = _type_clip(f"nf{i}", lx, yy, size, n, begin, cps=110)
        out.append(clip + f'<g clip-path="url(#nf{i})">{s}</g>')
        begin = begin + min(end - begin, 0.22) + 0.04
    out.append(f'<g opacity="0">{row}<set attributeName="opacity" to="1" begin="{begin:.2f}s"/></g>')
    begin += 0.25

    # final prompt + blinking block cursor
    cx_ = rx + mono_width("$ ", 20)
    out.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{begin:.2f}s"/>'
               f'{t(rx, y, "$", 20, PHOS, weight=700, extra=chr(32) + "filter=" + chr(34) + "url(#glow)" + chr(34))}'
               f'{cursor(cx_, y - 17, 12, 21, PHOS)}</g>')

    H = int(y + 46)
    H = max(H, ay0 + len(rows) * lh + 46)
    out.insert(0, frame(W, H, PHOS, title="tty1 :: neofetch", tag="EST. 2025"))
    body = defs() + "".join(out) + scanlines(W, H)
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
    H = 560
    out = [frame(W, H, PHOS, title="tty2 :: activity", tag=f"{_num(total)} CONTRIBUTIONS")]
    out.append(title_row("ACTIVITY", "activity", PHOS, x=40, y=136))
    hw = text_width("ACTIVITY", 40, "h")
    out.append(t(40 + hw + 22, 135, f"// {_num(total)} contributions in the last year", 18, STEEL))

    nz = sorted(c for _, c in cal if c > 0)

    def q(p):
        return nz[min(len(nz) - 1, int(p * len(nz)))] if nz else 1
    th = [q(.25), q(.5), q(.8)]
    scale = ["#16211b", _mix(PHOS, BAR, .28), _mix(PHOS, BAR, .55), PHOS, AMBER]

    def level(c):
        if c <= 0:
            return 0
        return 1 if c <= th[0] else 2 if c <= th[1] else 3 if c <= th[2] else 4

    first = cal[0][0]
    off = (first.weekday() + 1) % 7                 # Sunday = row 0
    ncols = max(1, math.ceil((off + len(cal)) / 7))
    label_w = 48
    pitch = min(20.0, (W - 12 - 80 - label_w) / ncols)
    cell = round(pitch - 4, 1)
    gw = ncols * pitch - (pitch - cell)
    gx = round(40 + label_w + ((W - 12 - 80 - label_w) - gw) / 2, 1)
    gy = 200
    gh = 7 * pitch - (pitch - cell)

    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(t(gx - 12, gy + r * pitch + cell - 3, name, 16, STEEL, anchor="end"))
    last_m, last_x = None, -99
    for col in range(ncols):
        idx = max(0, col * 7 - off)
        if idx >= len(cal):
            break
        d = cal[idx][0]
        if d.month != last_m:
            x = gx + col * pitch
            if not (col == 0 and d.day > 7) and x - last_x > 40:
                out.append(t(x, gy - 12, d.strftime("%b"), 16, STEEL))
                last_x = x
            last_m = d.month

    cells = []
    for i, (d, c) in enumerate(cal):
        col, row = divmod(off + i, 7)
        lv = level(c)
        cells.append(f'<rect x="{gx + col*pitch:.1f}" y="{gy + row*pitch:.1f}" width="{cell}" height="{cell}" fill="{scale[lv]}"/>')
    # once-only sweep, column by column
    steps = ";".join(f"{min(gw + 4, k * pitch):.1f}" for k in range(ncols + 1))
    sweep = 1.8
    out.append(f'<clipPath id="sweep"><rect x="{gx-2}" y="{gy-2}" width="0" height="{gh+4}">'
               f'<animate attributeName="width" values="{steps}" dur="{sweep}s" begin="0.4s" fill="freeze" calcMode="discrete"/>'
               f'</rect></clipPath>')
    out.append(f'<g clip-path="url(#sweep)">{"".join(cells)}</g>')
    # scan head riding the sweep, then gone
    out.append(f'<rect x="{gx-2}" y="{gy-6}" width="3" height="{gh+12}" fill="{PHOS}" filter="url(#glow)" opacity="0">'
               f'<set attributeName="opacity" to="1" begin="0.4s"/>'
               f'<animate attributeName="x" values="{";".join(f"{gx - 2 + k * pitch:.1f}" for k in range(ncols + 1))}" '
               f'dur="{sweep}s" begin="0.4s" fill="freeze" calcMode="discrete"/>'
               f'<set attributeName="opacity" to="0" begin="{0.4 + sweep:.2f}s"/></rect>')

    # legend + date range
    ly = gy + gh + 34
    lx = gx + gw
    lg = [t(lx, ly, "more", 16, STEEL, anchor="end")]
    lx -= mono_width("more", 16) + 10 + cell
    for i in range(4, -1, -1):
        lg.append(f'<rect x="{lx:.1f}" y="{ly - cell + 2:.1f}" width="{cell}" height="{cell}" fill="{scale[i]}"/>')
        lx -= cell + 4
    lg.append(t(lx + cell - 6, ly, "less", 16, STEEL, anchor="end"))
    out.append("".join(lg))
    out.append(t(gx, ly, f"{_fmt(cal[0][0], True)} — {_fmt(cal[-1][0], True)}", 16, MUTED))

    # four iron plates
    best, cur = _streaks(cal)
    busiest = max(cal, key=lambda x: (x[1], x[0]))
    pl = lambda n, w: f"{w}{'' if n == 1 else 's'}"
    metrics = [
        ("total", _num(total), "", "past year"),
        ("longest_streak", str(best[0]), pl(best[0], "day"),
         f"{_fmt(best[1])} – {_fmt(best[2])}" if best[0] else "none yet"),
        ("current_streak", str(cur[0]), pl(cur[0], "day"),
         (f"{_fmt(cur[1])} – {_fmt(cur[2])}" if cur[0] > 1 else f"since {_fmt(cur[1])}") if cur[0] else "starts today"),
        ("busiest_day", str(busiest[1]), "", _fmt(busiest[0], True) if busiest[1] else "none yet"),
    ]
    py0 = ly + 30
    ph = 116
    gap = 26
    pw = (W - 12 - 80 - 9 - 3 * gap) / 4
    for i, (label, val, unit, sub) in enumerate(metrics):
        col = PHOS if i % 2 == 0 else AMBER
        x = 40 + i * (pw + gap)
        g = [plate(x, py0, pw, ph, col)]
        g.append(t(x + 22, py0 + 32, label, 17, STEEL, weight=700))
        vs = 58
        while text_width(val, vs, "v") + (mono_width(" " + unit, 18) if unit else 0) > pw - 44 and vs > 30:
            vs -= 2
        g.append(t(x + 22, py0 + 82, val, vs, col, "v", extra='filter="url(#glow)"'))
        if unit:
            g.append(t(x + 22 + text_width(val, vs, "v") + 8, py0 + 82, unit, 18, TEXT))
        g.append(t(x + 22, py0 + 104, _fit(sub, 16, pw - 44), 16, MUTED))
        out.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{0.5 + sweep + i*0.15:.2f}s"/>{"".join(g)}</g>')

    assert py0 + ph + 9 < H - 12, py0 + ph
    body = defs() + "".join(out) + scanlines(W, H)
    return svg(W, H, body, f"Contribution activity — {_num(total)} contributions in the last year")


def render(data):
    return {"neofetch.svg": neofetch(data), "heatmap.svg": heatmap(data)}


if __name__ == "__main__":
    for name, text in render(load_data()).items():
        (ASSETS / name).write_text(text)
        print(f"wrote assets/{name} ({len(text)//1024} KB)")
