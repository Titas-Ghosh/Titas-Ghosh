"""Records: the open-source ledger (oss.svg) and the experience log (chronicle.svg).
Style: iron plates x retro terminal (see theme.py).

render(data) -> {"oss.svg": ..., "chronicle.svg": ...}
Run standalone from the profile dir:  PYTHONPATH=scripts python3 scripts/components/records.py
"""
import datetime as dt
import math
import unicodedata

from theme import (ASSETS, PLATE, BAR, STEEL, TEXT, MUTED, DIM, PHOS, AMBER, CYAN, RED,
                   svg, t, defs, frame, plate, title_row, scanlines, cursor, typed, prompt,
                   check, mono_width, load_data)

OWNER = "Titas-Ghosh"
W = 1200
X0, X1 = 40, 1150            # content column (plates' shadows reach X1 + 9)
ALLOWED = set(chr(c) for c in range(32, 127)) | set("·—–•")
_SUBS = {"‘": "'", "’": "'", "“": '"', "”": '"', "…": "...",
         "→": "->", "←": "<-", " ": " "}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


# ── helpers ────────────────────────────────────────────────────────────────
def clean(s):
    """Restrict text to the glyphs present in the embedded font subsets."""
    s = "".join(_SUBS.get(c, c) for c in str(s or ""))
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    s = unicodedata.normalize("NFC", s)
    # letters from other scripts become "?", symbols / emoji are dropped
    out = "".join(c if c in ALLOWED else ("?" if c.isalnum() else "") for c in s)
    return " ".join(out.split())


def fit(s, px, size):
    """Truncate a mono string (with '...') so it renders within px."""
    n = int(px // (size * 0.6))
    if len(s) <= n:
        return s
    return s[:max(0, n - 3)].rstrip() + "..." if n > 3 else s[:max(0, n)]


def mwrap(s, px, size):
    """Greedy word wrap for mono text."""
    n = max(8, int(px // (size * 0.6)))
    lines, cur = [], ""
    for w in s.split():
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= n:
            cur += " " + w
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return [fit(l, px, size) for l in lines] or [""]


def pdate(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except (TypeError, ValueError):
        return None


def reveal(inner, begin, dur=0.35, dy=0):
    """One-shot fade (+ small drop) that freezes in its final state."""
    mv = tr = ""
    if dy:
        tr = f' transform="translate(0 {dy})"'
        mv = (f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" '
              f'begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/>')
    return (f'<g opacity="0"{tr}><animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" '
            f'dur="{dur}s" fill="freeze"/>{mv}{inner}</g>')


def type_line(uid, x, y, size, width, inner, begin, cps=70):
    """Typewriter reveal of a whole multi-colour line: a clip grows in character steps."""
    cw = size * 0.6
    n = max(1, math.ceil(width / cw))
    step = max(1, n // 40)                       # cap the number of keyframes
    vals = [f"{min(width, cw * i):.0f}" for i in range(0, n + step, step)]
    dur = n / cps
    clip = (f'<clipPath id="{uid}"><rect x="{x}" y="{y - size * 1.1:.0f}" width="0" height="{size * 1.6:.0f}">'
            f'<animate attributeName="width" values="{";".join(vals)}" dur="{dur:.2f}s" begin="{begin:.2f}s" '
            f'fill="freeze" calcMode="discrete"/></rect></clipPath>')
    return clip + f'<g clip-path="url(#{uid})">{inner}</g>', begin + dur


def open_icon(cx, cy, c):
    return f'<rect x="{cx-6}" y="{cy-6}" width="12" height="12" fill="none" stroke="{c}" stroke-width="2.4"/>'


def closed_icon(cx, cy, c):
    s = 6
    return (f'<path d="M{cx-s} {cy-s} L{cx+s} {cy+s} M{cx+s} {cy-s} L{cx-s} {cy+s}" '
            f'stroke="{c}" stroke-width="2.6" stroke-linecap="square"/>')


# ── open source ────────────────────────────────────────────────────────────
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
    n_up = sum(1 for _, e in ranked if e["merged"])

    def ocolor(owner):
        o = owner.lower()
        if o == "controlcore-project":
            return PHOS
        if o == "chaoss":
            return AMBER
        return CYAN

    b = []
    y = 154
    # ── counters
    counters = [(len(merged), "MERGED", PHOS), (len(prs), "OPENED", CYAN),
                (n_up, "UPSTREAMS", AMBER), (len(opened), "IN REVIEW", AMBER)]
    cw, gap, ch = 255, 30, 128
    for i, (n, lab, c) in enumerate(counters):
        x = X0 + i * (cw + gap)
        num, _ = typed(x + 24, y + 78, str(n), 78, c, 0.25 + i * 0.18, 10, "v", uid=f"cnt{i}")
        b.append(plate(x, y, cw, ch, c) + num
                 + t(x + 26, y + 108, lab, 18, STEEL, "m", 700, extra='letter-spacing="2"'))
    y += ch + 40

    # ── BY PROJECT: terminal bar chart in one or two columns
    rows = [(o, e["merged"], e["total"], ocolor(o)) for o, e in ranked[:6]]
    rest = ranked[6:]
    if rest:
        rows.append((f"+{len(rest)} more", sum(e["merged"] for _, e in rest),
                     sum(e["total"] for _, e in rest), MUTED))
    ncol = 2 if len(rows) > 3 else 1
    rpc = max(1, math.ceil(len(rows) / ncol))
    rh = 40
    ph = 42 + 26 + rpc * rh + 4
    legend = "merged / opened" if any(r[1] != r[2] for r in rows) else "merged"
    b.append(plate(X0, y, X1 - X0, ph, PHOS, "~/open-source/by-project", legend, STEEL))
    if not rows:
        b.append(t(X0 + 30, y + 92, "0 projects yet - the first PR is on its way", 18, MUTED))
    else:
        colw = (X1 - X0 - 60 - (ncol - 1) * 50) / ncol
        name_w = min(20, max(len(clean(r[0])) for r in rows)) * 10.8
        top = max(1, max(r[1] for r in rows))
        bs, bg = 12, 4                                   # block size, gap
        cnt_w = max(len(str(r[1]) + (f"/{r[2]}" if r[2] != r[1] else "")) for r in rows) * 10.8
        bar_w = colw - name_w - 20 - cnt_w - 16
        slots = max(1, int((bar_w + bg) // (bs + bg)))
        per = max(1, math.ceil(top / slots))             # PRs per block
        for i, (o, m, tot, c) in enumerate(rows):
            col, rr = divmod(i, rpc)
            x = X0 + 30 + col * (colw + 50)
            ry = y + 42 + 40 + rr * rh
            nm = fit(clean(o), name_w, 18)
            cnt = str(m) + (f"/{tot}" if tot != m else "")
            row = [t(x, ry, nm, 18, TEXT)]
            bx = x + name_w + 20
            filled = math.ceil(m / per) if m else 0
            nb = max(filled, math.ceil(top / per))
            for k in range(nb):
                rx = bx + k * (bs + bg)
                row.append(f'<rect x="{rx:.1f}" y="{ry-13}" width="{bs}" height="{bs+2}" fill="{BAR}"/>')
                if k < filled:
                    at = 0.9 + i * 0.12 + k * 0.035
                    row.append(f'<rect x="{rx:.1f}" y="{ry-13}" width="{bs}" height="{bs+2}" fill="{c}" opacity="0">'
                               f'<set attributeName="opacity" to="1" begin="{at:.2f}s" fill="freeze"/></rect>')
            row.append(t(x + colw, ry, cnt, 18, c, "m", 700, "end"))
            b.append("".join(row))
        if per > 1:
            b.append(t(X1 - 24, y + ph - 14, f"1 block = {per} PRs", 15, MUTED, anchor="end"))
    y += ph + 40

    # ── PR log well
    year = data.get("year") or dt.date.today().year

    def fdate(p):
        d = pdate(p.get("merged_at") or p.get("created_at"))
        if not d:
            return "--"
        return f"{d.month:02d}-{d.day:02d}" if d.year == year else f"{MONTHS[d.month-1]} {d.year % 100:02d}"

    shown = prs[:9]
    size, lh = 18, 33
    adv = size * 0.6
    n_lines = max(1, len(shown))
    wh = 66 + n_lines * lh + 50
    b.append(f'<rect x="{X0}" y="{y}" width="{X1-X0}" height="{wh}" fill="{BAR}" stroke="{STEEL}" stroke-width="3"/>')
    ix = X0 + 26
    cmd = "gh pr list --author @me --state all"
    head, t_end = typed(ix + mono_width("$ ", 20), y + 44, cmd, 20, TEXT, 0.4, 40, uid="prcmd", glow=False)
    b.append(t(ix, y + 44, "$ ", 20, DIM, weight=700) + head)
    b.append(f'<line x1="{X0+16}" y1="{y+62}" x2="{X1-16}" y2="{y+62}" stroke="{STEEL}" stroke-opacity=".35" stroke-dasharray="4 6"/>')
    first = y + 62 + 34
    begin = t_end + 0.15
    if not shown:
        ln, begin = type_line("pr0", ix, first, size, 560,
                              t(ix, first, "no pull requests match your search", size, MUTED), begin)
        b.append(ln)
    else:
        repos = [fit(clean(p["repo"].split("/", 1)[1]), 16 * adv, size) for p in shown]
        nums = ["#" + str(p.get("number", "")) for p in shown]
        dates = [fdate(p) for p in shown]
        rcol = ix + 30
        ncol_x = rcol + max(len(r) for r in repos) * adv + adv * 1.5
        tcol = ncol_x + max(len(n) for n in nums) * adv + adv * 1.5
        dright = X1 - 26
        tmax = dright - max(len(d) for d in dates) * adv - adv * 3 - tcol
        for i, p in enumerate(shown):
            ly = first + i * lh
            st = "merged" if p.get("merged_at") else ("open" if p.get("state") == "open" else "closed")
            oc = ocolor(p["repo"].split("/")[0])
            icon = (check(ix + 3, ly - 6, 16, PHOS) if st == "merged"
                    else open_icon(ix + 9, ly - 6, AMBER) if st == "open"
                    else closed_icon(ix + 9, ly - 6, RED))
            title = fit(clean(p.get("title", "")), tmax, size)
            inner = (icon + t(rcol, ly, repos[i], size, oc, "m", 700, extra='filter="url(#glow)"')
                     + t(ncol_x, ly, nums[i], size, MUTED)
                     + t(tcol, ly, title, size, TEXT if st != "closed" else MUTED)
                     + t(dright, ly, dates[i], size, AMBER if st == "open" else STEEL, anchor="end"))
            width = dright - ix + 4
            ln, end = type_line(f"pr{i}", ix - 4, ly, size, width, inner, begin, cps=220)
            b.append(ln)
            begin = end + 0.06
    cy = first + n_lines * lh + 4
    b.append(reveal(t(ix, cy, "$ ", 20, DIM, weight=700) + cursor(ix + mono_width("$ ", 20), cy - 17, 11, 21), begin, 0.1))
    y += wh + 44

    # ── footer
    md = sorted(d for d in (pdate(p.get("merged_at")) for p in merged) if d)
    foot = (f"first merged PR: {md[0].isoformat()} · latest: {md[-1].isoformat()}" if md
            else "first merged PR: pending · latest: pending")
    b.append(t(X0, y, "# " + foot, 18, MUTED))
    H = y + 40
    body = (defs() + frame(W, H, PHOS, title="tty3 :: ~/open-source", tag="LIVE")
            + title_row("OPEN SOURCE", "open-source", PHOS, y=112) + "".join(b) + scanlines(W, H))
    title = (f"Open source: {len(merged)} merged pull requests across {n_up} upstream projects, "
             f"{len(prs)} opened, {len(opened)} in review")
    return svg(W, H, body, title)


# ── chronicle ──────────────────────────────────────────────────────────────
ENTRIES = [
    {"when": "MAY 2026 — NOW", "org": "Samsung PRISM", "role": "Research Intern",
     "where": "Samsung R&D Institute India", "loc": "Remote", "live": True, "c": PHOS,
     "bullets": ["Fixed a Python simulation engine so packet delivery reflects outages, recovery and battery drain",
                 "Validated Graph, Markov and Queueing models across 14 controlled cases",
                 "Reproducible benchmarks over 15 scenarios; pytest + TS checks in CI",
                 "Wired the Python sim into a React dashboard via Pyodide, with drift checks"]},
    {"when": "DEC 2025 — APR 2026", "org": "IIT Roorkee", "role": "Research Intern",
     "where": "SAFETRIP Lab", "loc": "Roorkee", "live": False, "c": AMBER,
     "bullets": ["Worked on automating complaint routing and maintenance tracking for government authorities",
                 "GPS geolocation + immutable timestamps for accountable, traceable reports",
                 "Built a Flutter app for crowdsourced road-damage and hazard reporting"]},
    {"when": "MAR 2025", "org": "ETHSF 2025", "role": "Bounty Winner",
     "where": "Ethereum global hackathon", "loc": "Devfolio", "live": False, "c": CYAN,
     "bullets": ["Built ChainSentinel, which flags potentially malicious wallets via on-chain behavioural analysis",
                 "Won a sponsored blockchain-security bounty with a 4-person team in 48 hours"]},
]


def chronicle(entries=ENTRIES):
    rail = 66
    px0, px1 = 112, X1
    fs, lh = 18.5, 29
    b = [prompt(X0, 172, "git log --graph --date=short", 20)]
    y0 = y = 206
    nodes = []
    for i, e in enumerate(entries):
        c = e["c"]
        pad = 32
        tx = px0 + pad
        maxw = px1 - px0 - pad * 2 - mono_width("- ", fs)
        blines = [mwrap(clean(bl), maxw, fs) for bl in e["bullets"]]
        nb = sum(len(x) for x in blines)
        ph = 150 + nb * lh + 22
        g = [plate(px0, y, px1 - px0, ph, c)]
        g.append(t(tx, y + 44, clean(e["when"]), 18, AMBER, "m", 700, extra='letter-spacing="1"'))
        if e.get("live"):
            g.append(t(px1 - pad, y + 44, "[ACTIVE]", 18, PHOS, "m", 700, "end", 'filter="url(#glow)"'))
        g.append(t(tx, y + 92, clean(e["org"]).upper(), 34, TEXT, "h"))
        role = " · ".join(clean(s) for s in (e["role"], e["where"], e["loc"]) if s)
        g.append(t(tx, y + 126, fit(role, px1 - px0 - pad * 2, 18), 18, STEEL))
        g.append(f'<line x1="{tx}" y1="{y+146}" x2="{px1-pad}" y2="{y+146}" stroke="{STEEL}" stroke-opacity=".35" stroke-dasharray="4 6"/>')
        by = y + 146 + 34
        for lines in blines:
            for k, ln in enumerate(lines):
                if k == 0:
                    g.append(t(tx, by, "-", fs, c, "m", 700))
                g.append(t(tx + mono_width("- ", fs), by, ln, fs, TEXT))
                by += lh
        begin = 0.3 + i * 0.45
        b.append(reveal("".join(g), begin, 0.4, 12))
        # rail node + git-graph connector
        ny = y + 38
        node = [f'<line x1="{rail+10}" y1="{ny}" x2="{px0-3}" y2="{ny}" stroke="{STEEL}" stroke-width="3"/>']
        if e.get("live"):
            node.append(f'<rect x="{rail-10}" y="{ny-10}" width="20" height="20" fill="{PHOS}" filter="url(#glow)">'
                        f'<animate attributeName="opacity" values="1;.15;1" dur="1.2s" repeatCount="indefinite" '
                        f'calcMode="discrete" keyTimes="0;.5;1"/></rect>')
        else:
            node.append(f'<rect x="{rail-9}" y="{ny-9}" width="18" height="18" fill="{BAR}" stroke="{c}" stroke-width="3"/>')
        nodes.append(reveal("".join(node), begin, 0.2))
        y += ph + 36
    top, bot = y0 + 38, y - 36
    b.insert(0, f'<line x1="{rail}" y1="{top}" x2="{rail}" y2="{bot}" stroke="{STEEL}" stroke-width="3"/>'
             f'<rect x="{rail-5}" y="{bot-5}" width="10" height="10" fill="{STEEL}"/>')
    b.extend(nodes)
    H = y + 20
    body = (defs() + frame(W, H, AMBER, title="tty4 :: ~/chronicle", tag=f"{len(entries)} commits")
            + title_row("CHRONICLE", "chronicle", AMBER, y=112) + "".join(b) + scanlines(W, H))
    return svg(W, H, body, "Experience: Samsung PRISM research intern (current), "
               "IIT Roorkee SAFETRIP Lab research intern, ETHSF 2025 bounty winner")


def render(data):
    return {"oss.svg": oss(data), "chronicle.svg": chronicle()}


if __name__ == "__main__":
    for name, text in render(load_data()).items():
        (ASSETS / name).write_text(text)
        print(f"wrote assets/{name} ({len(text)//1024} KB)")
