"""Records: open-source ledger (oss.svg), the council poll (council.svg) and
the illuminated chronicle of experience (chronicle.svg).

render(data) -> {"oss.svg": ..., "council.svg": ..., "chronicle.svg": ...}
Run standalone from the profile dir:  PYTHONPATH=scripts python3 scripts/components/records.py
"""
import datetime as dt
import json
import math
import unicodedata
from xml.sax.saxutils import escape

from theme import (ASSETS, BG, PANEL, PANEL2, LINE, TEXT, STEEL, MUTED, EMERALD, CYAN,
                   VIOLET, GOLD, ROSE, svg, t, defs, frame, title_row, diamond, sparks,
                   mono_width, load_data, text_width, wrap, arch_path, chamfer_path, curl,
                   flourish, medallion)

OWNER = "Titas-Ghosh"
W = 1200
ALLOWED = set(chr(c) for c in range(32, 127)) | set("·—–•")
_SUBS = {"‘": "'", "’": "'", "“": '"', "”": '"', "…": "...",
         "→": "->", "←": "<-", " ": " "}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
TEAL = "#7fe3d0"   # sixth tint, derived from the emerald/cyan pair


# ── helpers ────────────────────────────────────────────────────────────────
def clean(s):
    """Restrict text to the glyphs present in the embedded font subsets."""
    s = "".join(_SUBS.get(c, c) for c in str(s or ""))
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    s = unicodedata.normalize("NFC", s)
    # letters from other scripts become "?", symbols / emoji are dropped
    out = "".join(c if c in ALLOWED else ("?" if c.isalnum() else "") for c in s)
    return " ".join(out.split())


def fit(s, px, size, cls="m"):
    """Truncate a string (with '...') so it renders within px."""
    if text_width(s, size, cls) <= px:
        return s
    while s and text_width(s + "...", size, cls) > px:
        s = s[:-1]
    return s.rstrip() + "..." if s else ""


def pdate(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except (TypeError, ValueError):
        return None


def spline(begin, dur):
    return (f'begin="{begin:.2f}s" dur="{dur}s" fill="freeze" calcMode="spline" keyTimes="0;1" '
            f'keySplines=".2 .8 .3 1"')


def reveal(inner, begin, dur=0.5, dx=0, dy=0):
    """One-shot fade (+ slide) that freezes in its final state."""
    mv, tr = "", ""
    if dx or dy:
        mv = (f'<animateTransform attributeName="transform" type="translate" from="{dx} {dy}" to="0 0" '
              f'{spline(begin, dur)}/>')
        tr = f' transform="translate({dx} {dy})"'
    return (f'<g opacity="0"{tr}><animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" '
            f'dur="{dur}s" fill="freeze"/>{mv}{inner}</g>')


def lozenge(x, y, s, fill, stroke=None, sw=1.5, ry=None):
    ry = ry or s
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<path d="M{x} {y-ry} L{x+s} {y} L{x} {y+ry} L{x-s} {y}Z" fill="{fill}"{st}/>'


def rule(x0, x1, y, c, op=0.55):
    """Ornamental rule: lozenge head, rule fading out to the right."""
    gid = f"rf{int(x0)}x{int(y)}"
    return (f'<linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
            f'<rect x="{x0+12}" y="{y-0.6}" width="{x1-x0-12}" height="1.2" fill="url(#{gid})"/>'
            + lozenge(x0 + 4, y, 4, BG, c, 1.2) + f'<circle cx="{x0+4}" cy="{y}" r="1.3" fill="{c}"/>')


def star(cx, cy, r, c, points=8, inner=.42):
    pts = []
    for k in range(points * 2):
        a = math.pi * k / points - math.pi / 2
        rr = r if k % 2 == 0 else r * inner
        pts.append(f"{cx + rr*math.cos(a):.1f} {cy + rr*math.sin(a):.1f}")
    return f'<path d="M{" L".join(pts)}Z" fill="{c}"/>'


def roman(n):
    out = ""
    for v, s in [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]:
        while n >= v:
            out += s; n -= v
    return out


def merge_icon(cx, cy, c):
    return (f'<g fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round">'
            f'<circle cx="{cx-4}" cy="{cy-6}" r="2.2"/><circle cx="{cx-4}" cy="{cy+6}" r="2.2"/>'
            f'<circle cx="{cx+5}" cy="{cy+1}" r="2.2"/><path d="M{cx-4} {cy-3.8} V{cy+3.8}"/>'
            f'<path d="M{cx-4} {cy-3.8} C{cx-4} {cy+1} {cx-1} {cy+1} {cx+2.8} {cy+1}"/></g>')


def open_icon(cx, cy, c, begin):
    return (f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="none" stroke="{c}" stroke-width="2">'
            f'<animate attributeName="r" values="5.5;4.2;5.5" dur="1.8s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="1;.45;1" dur="1.8s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'</circle><circle cx="{cx}" cy="{cy}" r="1.6" fill="{c}"/>')


def closed_icon(cx, cy, c):
    s = 4.5
    return (f'<path d="M{cx-s} {cy-s} L{cx+s} {cy+s} M{cx+s} {cy-s} L{cx-s} {cy+s}" '
            f'stroke="{c}" stroke-width="2" stroke-linecap="round"/>')


# ── open source ────────────────────────────────────────────────────────────
ORG_COLORS = [EMERALD, CYAN, VIOLET, GOLD, ROSE, TEAL]


def oss(data):
    login = (data.get("login") or OWNER).lower()
    prs = [p for p in (data.get("prs") or [])
           if "/" in str(p.get("repo", "")) and p["repo"].split("/")[0].lower() not in (login, OWNER.lower())]
    merged = [p for p in prs if p.get("merged_at")]
    opened = [p for p in prs if p.get("state") == "open"]
    owners = {}
    for p in prs:
        e = owners.setdefault(p["repo"].split("/")[0], {"merged": 0, "total": 0})
        e["total"] += 1
        e["merged"] += 1 if p.get("merged_at") else 0
    ranked = sorted(owners.items(), key=lambda kv: (-kv[1]["merged"], -kv[1]["total"], kv[0].lower()))
    color = {o: ORG_COLORS[i % len(ORG_COLORS)] for i, (o, _) in enumerate(ranked[:6])}
    n_up = sum(1 for _, e in ranked if e["merged"])

    H = 832
    b = [defs(), frame(W, H, EMERALD), sparks(W, H, 14, 7, [EMERALD, CYAN]),
         title_row("OPEN SOURCE", "merged into other people's code", EMERALD)]

    # ── medallion counters, linked by a chain of lozenges
    counters = [(len(merged), "MERGED", EMERALD), (len(prs), "OPENED", CYAN),
                (n_up, "UPSTREAMS", VIOLET), (len(opened), "IN REVIEW", GOLD)]
    r, my = 64, 200
    xs = [165 + i * 290 for i in range(4)]
    for i in range(3):
        a, z = xs[i] + r + 12, xs[i + 1] - r - 12
        m = (a + z) / 2
        b.append(f'<line x1="{a}" y1="{my}" x2="{z}" y2="{my}" stroke="{LINE}" stroke-width="1.2" stroke-dasharray="1 5" stroke-linecap="round"/>'
                 + lozenge(m, my, 7, BG, MUTED, 1.2) + lozenge(m, my, 2.5, MUTED))
    for i, (n, lab, c) in enumerate(counters):
        x = xs[i]
        s = str(n)
        size = min(44, 2 * (r - 22) / max(0.1, text_width(s, 1, "d")))
        inner = (medallion(x, my, r, c, 40 + i * 6)
                 + t(x, my + size * 0.36, s, round(size, 1), c, "s", 600, "middle", 'filter="url(#glow)"')
                 + lozenge(x, my + r + 4, 5, c)
                 + t(x, my + r + 36, lab, 16, STEEL, "d", 700, "middle", 'letter-spacing="3"'))
        b.append(reveal(inner, 0.15 + i * 0.14, 0.7, 0, 10))

    # ── divider
    b.append(flourish(W / 2, 326, 520, EMERALD))

    py0 = 352
    # ── ledger: BY PROJECT (unboxed)
    lx, lw = 56, 384
    b.append(t(lx, py0 + 22, "BY PROJECT", 18, TEXT, "d", 700, extra='letter-spacing="3"'))
    rows = [(o, e["merged"], e["total"], color[o]) for o, e in ranked[:6]]
    rest = ranked[6:]
    if rest:
        rows.append((f"{len(rest)} more", sum(e["merged"] for _, e in rest),
                     sum(e["total"] for _, e in rest), MUTED))
    legend = "merged / opened" if any(rr[1] != rr[2] for rr in rows) else "merged"
    b.append(t(lx + lw, py0 + 22, legend, 17, MUTED, "si", 500, "end"))
    b.append(rule(lx, lx + lw, py0 + 38, EMERALD))
    if not rows:
        b.append(t(lx + lw / 2, py0 + 170, "no pull requests yet", 22, STEEL, "si", 500, "middle"))
        b.append(t(lx + lw / 2, py0 + 198, "the first chapter is being written", 17, MUTED, "si", 500, "middle"))
    else:
        top = max(1, max(rr[1] for rr in rows))
        step = min(60, 372 / len(rows))
        for i, (o, m, tot, c) in enumerate(rows):
            y = py0 + 76 + i * step
            cnt = str(m) + (f" / {tot}" if tot != m else "")
            cw = text_width(cnt, 16, "m") + 8
            nm = fit(clean(o), lw - cw - 20, 21, "s")
            bw = (lw - 14) * m / top
            begin = 0.8 + i * 0.15
            row = (t(lx, y, nm, 21, TEXT, "s", 600)
                   + t(lx + lw, y - 1, cnt, 16, c, "m", 700, "end")
                   + f'<line x1="{lx}" y1="{y+14}" x2="{lx+lw}" y2="{y+14}" stroke="{LINE}" stroke-width="1"/>')
            if bw > 0:
                row += (f'<rect x="{lx}" y="{y+12}" width="0" height="4" rx="2" fill="{c}" opacity=".9">'
                        f'<animate attributeName="width" from="0" to="{bw:.1f}" {spline(begin, 1.1)}/></rect>'
                        f'<g><animateTransform attributeName="transform" type="translate" from="0 0" to="{bw:.1f} 0" {spline(begin, 1.1)}/>'
                        + lozenge(lx, y + 14, 6, BG, c, 1.6, 7) + lozenge(lx, y + 14, 2.2, c) + "</g>")
            else:
                row += lozenge(lx, y + 14, 4, BG, MUTED, 1.2)
            b.append(reveal(row, begin - 0.2, 0.4))

    # ── terminal in a pointed-arch window
    tx, tw, th, rise = 476, 668, 404, 58
    b.append(f'<path d="{arch_path(tx-8, py0-8, tw+16, th+16, rise+6)}" fill="none" stroke="{EMERALD}" stroke-opacity=".25"/>')
    b.append(f'<path d="{arch_path(tx, py0, tw, th, rise)}" fill="{BG}" stroke="{EMERALD}" stroke-opacity=".55" stroke-width="1.4"/>')
    hy = py0 + rise
    b.append(f'<line x1="{tx}" y1="{hy}" x2="{tx+tw}" y2="{hy}" stroke="{LINE}"/>')
    cxw = tx + tw / 2
    b.append(lozenge(cxw, py0 + 22, 5, BG, EMERALD, 1.3) + f'<circle cx="{cxw}" cy="{py0+22}" r="1.4" fill="{EMERALD}"/>')
    b.append(t(cxw, hy - 12, "titas@oss : ~/contributions", 14, MUTED, anchor="middle"))
    for k, c in enumerate([ROSE, GOLD, EMERALD]):
        b.append(lozenge(tx + 28 + k * 18, hy - 17, 5, c))
    ix = tx + 24
    prompt_y = hy + 36
    b.append(t(ix, prompt_y, "$", 15, EMERALD, "m", 700) + t(ix + 18, prompt_y, "gh pr list --author @me --state all", 15, TEXT))

    year = data.get("year") or dt.date.today().year

    def fdate(p):
        d = pdate(p.get("merged_at") or p.get("created_at"))
        if not d:
            return "--"
        return f"{d.month:02d}-{d.day:02d}" if d.year == year else f"{MONTHS[d.month-1]} {d.year % 100:02d}"

    shown = prs[:9]
    line_h, size = 28, 15
    adv = size * 0.6
    first_y = prompt_y + 32
    if not shown:
        b.append(reveal(t(ix, first_y, "fatal: no merged commits yet - watch this space", size, MUTED), 0.6))
        n_lines = 1
    else:
        repos = [fit(clean(p["repo"].split("/", 1)[1]), 16 * adv, size) for p in shown]
        nums = ["#" + str(p.get("number", "")) for p in shown]
        dates = [fdate(p) for p in shown]
        rcol = ix + 26
        ncol = rcol + max(len(x) for x in repos) * adv + adv
        tcol = ncol + max(len(x) for x in nums) * adv + adv
        dright = tx + tw - 24
        tmax = dright - max(len(x) for x in dates) * adv - adv * 2 - tcol
        for i, p in enumerate(shown):
            y = first_y + i * line_h
            st = "merged" if p.get("merged_at") else ("open" if p.get("state") == "open" else "closed")
            oc = color.get(p["repo"].split("/")[0], STEEL)
            begin = 0.9 + i * 0.16
            icon = (merge_icon(ix + 8, y - 5, EMERALD) if st == "merged"
                    else open_icon(ix + 8, y - 5, GOLD, begin) if st == "open"
                    else closed_icon(ix + 8, y - 5, MUTED))
            line = (icon + t(rcol, y, repos[i], size, oc, "m", 700)
                    + t(ncol, y, nums[i], size, MUTED)
                    + t(tcol, y, fit(clean(p.get("title", "")), tmax, size), size, STEEL if st != "closed" else MUTED)
                    + t(dright, y, dates[i], size, GOLD if st == "open" else MUTED, anchor="end"))
            b.append(reveal(line, begin, 0.45, -14, 0))
        n_lines = len(shown)
    cur_y = first_y + n_lines * line_h + 4
    b.append(reveal(t(ix, cur_y, "$", 15, EMERALD, "m", 700)
                    + f'<rect x="{ix+18}" y="{cur_y-14}" width="9" height="18" fill="{EMERALD}">'
                    f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" '
                    f'repeatCount="indefinite"/></rect>', 0.9 + n_lines * 0.16 + 0.2, 0.3))

    # ── footer
    md = sorted(d for d in (pdate(p.get("merged_at")) for p in merged) if d)

    def long(d):
        return f"{d.day} {MONTHS[d.month-1]} {d.year}"
    foot = (f"first merged PR: {long(md[0])}  ·  latest: {long(md[-1])}" if md
            else "first merged PR: yet to come  ·  latest: yet to come")
    fy = H - 40
    fw = text_width(foot, 19, "si")
    b.append(t(W / 2, fy, foot, 19, MUTED, "si", 500, "middle"))
    b.append(lozenge(W / 2 - fw / 2 - 18, fy - 6, 4, EMERALD) + lozenge(W / 2 + fw / 2 + 18, fy - 6, 4, EMERALD))

    title = (f"Open source: {len(merged)} merged pull requests across {n_up} upstream projects, "
             f"{len(prs)} opened, {len(opened)} in review")
    return svg(W, H, "".join(b), title)


# ── council (poll) ─────────────────────────────────────────────────────────
POLL_COLORS = [EMERALD, CYAN, VIOLET, GOLD, ROSE, TEAL]
DEFAULT_POLL = {"question": "What should I build next?",
                "options": [{"id": "sentinel", "label": "Network anomaly sentinel"},
                            {"id": "netsim", "label": "In-browser network simulator"},
                            {"id": "seclint", "label": "Open-source security linter"},
                            {"id": "surprise", "label": "Surprise me"}],
                "votes": {}, "total": 0}


def load_poll():
    try:
        return json.loads((ASSETS / "poll.json").read_text())
    except (OSError, ValueError):
        return DEFAULT_POLL


def pennant(x, y, L, h, notch):
    """Swallow-tailed banner hanging from a staff at x, vertical centre y."""
    return (f"M{x} {y-h/2}H{x+L}L{x+L-notch} {y}L{x+L} {y+h/2}H{x}Z")


def council(poll):
    opts = [o for o in (poll.get("options") or []) if isinstance(o, dict)][:8]
    votes = poll.get("votes") or {}

    def vcount(o):
        try:
            return max(0, int(votes.get(o.get("id"), 0)))
        except (TypeError, ValueError):
            return 0
    counts = [vcount(o) for o in opts]
    total = sum(counts)
    top = max(counts) if counts else 0

    row_h, oy = 58, 182
    H = max(400, oy + len(opts) * row_h + 74)
    q = fit(clean(poll.get("question") or "What should I build next?"), 560, 21, "si")
    b = [defs(), frame(W, H, VIOLET), sparks(W, H, 10, 11, [VIOLET, CYAN]),
         title_row("COUNCIL", q, VIOLET)]

    # medallions flanking the title: a crest (left) and the tally (right)
    my = 80
    b.append(medallion(120, my, 46, VIOLET, 50) + star(120, my, 17, VIOLET, 8, .38)
             + f'<circle cx="120" cy="{my}" r="4" fill="{BG}"/>')
    tsz = min(28, 58 / max(0.1, text_width(str(total), 1, "m")))
    b.append(medallion(W - 120, my, 46, VIOLET, 50)
             + t(W - 120, my + tsz * 0.36, str(total), round(tsz, 1), VIOLET, "m", 700, "middle", 'filter="url(#glow)"'))
    b.append(t(W - 120, my + 66, "VOTES" if total != 1 else "VOTE", 13, MUTED, "d", 700, "middle", 'letter-spacing="3"'))

    lab_x, staff_x, ban_max = 96, 520, 470
    h, notch = 30, 14
    # staff with finials
    sy0, sy1 = oy - 22, oy + max(0, len(opts) - 1) * row_h + 22
    b.append(f'<line x1="{staff_x}" y1="{sy0}" x2="{staff_x}" y2="{sy1}" stroke="{STEEL}" stroke-width="2.5" stroke-linecap="round"/>'
             + lozenge(staff_x, sy0 - 8, 6, VIOLET, None, 0, 10) + f'<circle cx="{staff_x}" cy="{sy1+5}" r="4" fill="{STEEL}"/>')
    for i, (o, n) in enumerate(zip(opts, counts)):
        c = POLL_COLORS[i % len(POLL_COLORS)]
        y = oy + i * row_h
        lead = total and n == top and n > 0
        lab = fit(clean(o.get("label") or o.get("id") or "?"), staff_x - lab_x - 60, 23, "s")
        pct = (100.0 * n / total) if total else 0.0
        L = max(notch + 10, ban_max * n / top) if top and n else 0
        begin = 0.5 + i * 0.18
        row = [lozenge(lab_x - 22, y, 5, c),
               t(lab_x, y + 7, lab, 23, TEXT if (lead or not total) else STEEL, "s", 600),
               # dotted leader to the staff
               f'<line x1="{lab_x + text_width(lab, 23, "s") + 14:.1f}" y1="{y+3}" x2="{staff_x-14}" y2="{y+3}" '
               f'stroke="{LINE}" stroke-dasharray="1 6" stroke-width="1.6" stroke-linecap="round"/>',
               # ghost banner (the empty track)
               f'<path d="{pennant(staff_x + 2, y, ban_max, h, notch)}" fill="{c}" fill-opacity=".04" '
               f'stroke="{c}" stroke-opacity=".22" stroke-dasharray="4 5"/>',
               f'<circle cx="{staff_x}" cy="{y-h/2+3}" r="3" fill="{BG}" stroke="{STEEL}" stroke-width="1.5"/>']
        if L:
            row.append(f'<g transform="translate({staff_x+2} 0)"><g transform="scale(0 1)">'
                       f'<animateTransform attributeName="transform" type="scale" from="0 1" to="1 1" {spline(begin, 1.2)}/>'
                       f'<path d="{pennant(0, y, L, h, notch)}" fill="{c}" fill-opacity=".85" filter="url(#glow)"/>'
                       f'<path d="M0 {y-h/2+4} H{max(0, L-notch-4):.1f}" stroke="{BG}" stroke-opacity=".35" stroke-width="1"/>'
                       f'<path d="M0 {y+h/2-4} H{max(0, L-notch-4):.1f}" stroke="{BG}" stroke-opacity=".35" stroke-width="1"/></g></g>')
        row.append(t(W - 150, y + 7, str(n), 20, c, "m", 700, "end"))
        row.append(t(W - 70, y + 7, f"{pct:.0f}%", 21, STEEL if total else MUTED, "si", 500, "end"))
        b.append(reveal("".join(row), 0.2 + i * 0.12, 0.5, 0, 6))
    if not opts:
        b.append(t(W / 2, oy + 20, "the council has not convened yet", 22, MUTED, "si", 500, "middle"))

    fy = H - 36
    if total == 0:
        msg = "no votes yet — be the first"
        b.append(lozenge(78, fy - 7, 5, GOLD) + t(96, fy, msg, 21, GOLD, "si", 500))
    else:
        msg = f"{total} vote{'s' if total != 1 else ''} cast · one per account"
        b.append(lozenge(78, fy - 7, 5, VIOLET) + t(96, fy, msg, 20, STEEL, "si", 500))
    b.append(t(W - 70, fy, "vote via the links below this card", 15, MUTED, "m", 400, "end"))
    return svg(W, H, "".join(b), f"Poll: {clean(poll.get('question'))} - {total} votes")


# ── chronicle ──────────────────────────────────────────────────────────────
ENTRIES = [
    {"when": "MAY 2026 — NOW", "org": "Samsung PRISM", "role": "Research Intern",
     "where": "Samsung R&D Institute India", "loc": "Remote", "live": True, "c": CYAN,
     "bullets": ["Fixed a Python simulation engine so packet delivery reflects outages, recovery and battery drain",
                 "Validated Graph, Markov and Queueing models across 14 controlled cases",
                 "Reproducible benchmarks over 15 scenarios; pytest + TS checks in CI",
                 "Wired the Python sim into a React dashboard via Pyodide, with drift checks"]},
    {"when": "DEC 2025 — APR 2026", "org": "IIT Roorkee", "role": "Research Intern",
     "where": "SAFETRIP Lab", "loc": "Roorkee", "live": False, "c": VIOLET,
     "bullets": ["Worked on automating complaint routing and maintenance tracking for government authorities",
                 "GPS geolocation + immutable timestamps for accountable, traceable reports",
                 "Built a Flutter app for crowdsourced road-damage and hazard reporting"]},
    {"when": "MAR 2025", "org": "ETHSF 2025", "role": "Bounty Winner",
     "where": "Ethereum global hackathon", "loc": "Devfolio", "live": False, "c": GOLD,
     "bullets": ["Built ChainSentinel, which flags potentially malicious wallets via on-chain behavioural analysis",
                 "Won a sponsored blockchain-security bounty with a 4-person team in 48 hours"]},
]


def chronicle(entries=ENTRIES):
    spine_x, x0, x1 = 104, 176, W - 64
    fs, lh = 20, 31
    mr = 40
    y = 136
    cards, nodes, node_ys = [], [], []
    for i, e in enumerate(entries):
        c = e["c"]
        pad = 30
        tx0 = x0 + pad
        blines = [wrap(clean(bl), fs, x1 - pad - tx0 - 26, "s") for bl in e["bullets"]]
        nb = sum(len(x) for x in blines)
        ch = 150 + nb * lh + 12
        g = []
        # panel: chamfered, a pointed-arch crest rising over the heading
        g.append(f'<path d="{chamfer_path(x0, y, x1-x0, ch, 18)}" fill="{PANEL}" fill-opacity=".72" stroke="{LINE}"/>')
        g.append(f'<path d="M{x0} {y+18} L{x0+18} {y} H{x0+150}" fill="none" stroke="{c}" stroke-width="2"/>')
        g.append(f'<path d="M{x1} {y+ch-18} L{x1-18} {y+ch} H{x1-150}" fill="none" stroke="{c}" stroke-width="2" stroke-opacity=".6"/>')
        g.append(curl(x0 + 150, y, 1, 1, c, .55, .7))
        # date
        g.append(t(tx0, y + 38, clean(e["when"]), 16, c, "d", 700, extra='letter-spacing="3"'))
        # org in blackletter with an illuminated initial
        org = clean(e["org"])
        g.append(f'<text x="{tx0}" y="{y+82}" class="d" font-size="34" font-weight="700" letter-spacing="1.5">'
                 f'<tspan fill="{c}" font-size="42" filter="url(#glow)">{escape(org[:1])}</tspan>'
                 f'<tspan fill="{TEXT}">{escape(org[1:])}</tspan></text>')
        # role + institution
        role = clean(e["role"]).upper()
        rw = text_width(role, 16, "d") + len(role) * 2
        g.append(t(tx0, y + 116, role, 16, c, "d", 700, extra='letter-spacing="2"')
                 + lozenge(tx0 + rw + 12, y + 110, 3.5, MUTED)
                 + t(tx0 + rw + 26, y + 116, clean(e["where"]), 21, STEEL, "si", 500))
        # top-right: place, and LIVE badge
        rx = x1 - pad
        if e.get("live"):
            bw, bh = 92, 28
            bx, byc = rx - bw, y + 33
            g.append(f'<path d="M{bx} {byc} L{bx+12} {byc-bh/2} H{bx+bw-12} L{bx+bw} {byc} L{bx+bw-12} {byc+bh/2} H{bx+12}Z" '
                     f'fill="{c}" fill-opacity=".12" stroke="{c}">'
                     f'<animate attributeName="stroke-opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></path>'
                     f'<circle cx="{bx+24}" cy="{byc}" r="4" fill="{c}">'
                     f'<animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
                     f'<circle cx="{bx+24}" cy="{byc}" r="4" fill="none" stroke="{c}">'
                     f'<animate attributeName="r" values="4;11" dur="1.6s" repeatCount="indefinite"/>'
                     f'<animate attributeName="stroke-opacity" values=".8;0" dur="1.6s" repeatCount="indefinite"/></circle>'
                     + t(bx + 36, byc + 5, "LIVE", 14, c, "d", 700, extra='letter-spacing="2"'))
            rx = bx - 18
        loc = clean(e["loc"])
        g.append(lozenge(rx - text_width(loc, 20, "si") - 12, y + 32, 3.5, c)
                 + t(rx, y + 39, loc, 20, MUTED, "si", 500, "end"))
        g.append(rule(tx0, x1 - pad, y + 138, c))
        by = y + 138 + 36
        for lines in blines:
            g.append(lozenge(tx0 + 6, by - 6, 4.5, BG, c, 1.3) + f'<circle cx="{tx0+6}" cy="{by-6}" r="1.4" fill="{c}"/>')
            for ln in lines:
                g.append(t(tx0 + 26, by, ln, fs, STEEL, "s", 600))
                by += lh
        begin = 0.3 + i * 0.5
        cards.append(reveal("".join(g), begin, 0.7, 22, 0))
        # spine medallion with roman numeral
        ny = y + 62
        node_ys.append(ny)
        node = (medallion(spine_x, ny, mr, c, 36 + i * 8)
                + t(spine_x, ny + 9, roman(len(entries) - i), 24, c, "d", 700, "middle", 'filter="url(#glow)"')
                + f'<path d="M{spine_x+mr+4} {ny} H{x0-6}" stroke="{c}" stroke-width="1.4" stroke-dasharray="2 4" opacity=".7"/>'
                + lozenge(x0 - 4, ny, 4, c))
        if e.get("live"):
            node += (f'<circle cx="{spine_x}" cy="{ny}" r="{mr}" fill="none" stroke="{c}" stroke-width="1.5">'
                     f'<animate attributeName="r" values="{mr};{mr+16}" dur="2s" repeatCount="indefinite"/>'
                     f'<animate attributeName="stroke-opacity" values=".8;0" dur="2s" repeatCount="indefinite"/></circle>')
        nodes.append(reveal(node, begin, 0.5))
        y += ch + 28
    H = y - 28 + 56
    top_y, bot_y = 120, H - 46
    cols = [e["c"] for e in entries]
    stops = "".join(f'<stop offset="{k/max(1, len(cols)-1):.2f}" stop-color="{c}"/>' for k, c in enumerate(cols))
    spine = (f'<line x1="{spine_x}" y1="{top_y}" x2="{spine_x}" y2="{bot_y}" stroke="{LINE}" stroke-width="2"/>'
             f'<line x1="{spine_x}" y1="{top_y}" x2="{spine_x}" y2="{bot_y}" stroke="url(#spg)" stroke-width="2.5" '
             f'stroke-dasharray="6 8" stroke-linecap="round">'
             f'<animate attributeName="stroke-dashoffset" from="0" to="-28" dur="1.2s" repeatCount="indefinite"/></line>'
             + lozenge(spine_x, top_y - 6, 6, BG, cols[0], 1.5, 9) + lozenge(spine_x, bot_y + 6, 6, BG, cols[-1], 1.5, 9)
             + curl(spine_x, bot_y + 15, 1, 1, cols[-1], .6, .6) + curl(spine_x, bot_y + 15, -1, 1, cols[-1], .6, .6))
    body = [defs(f'<linearGradient id="spg" x1="0" y1="{node_ys[0]}" x2="0" y2="{node_ys[-1]}" '
                 f'gradientUnits="userSpaceOnUse">{stops}</linearGradient>'),
            frame(W, H, VIOLET), sparks(W, H, 12, 23, [CYAN, VIOLET, GOLD]),
            title_row("CHRONICLE", "where I've been building", VIOLET),
            spine, "".join(cards), "".join(nodes)]
    return svg(W, H, "".join(body), "Experience: Samsung PRISM research intern (current), "
               "IIT Roorkee SAFETRIP Lab research intern, ETHSF 2025 bounty winner")


def render(data):
    return {"oss.svg": oss(data), "council.svg": council(load_poll()), "chronicle.svg": chronicle()}


if __name__ == "__main__":
    for name, text in render(load_data()).items():
        (ASSETS / name).write_text(text)
        print(f"wrote assets/{name} ({len(text)//1024} KB)")
