"""BUILDS (project cards) and ARSENAL (skills) graphics."""
import re, textwrap
from xml.sax.saxutils import escape
from theme import (ASSETS, BG, PANEL, PANEL2, LINE, TEXT, STEEL, MUTED, EMERALD, CYAN, VIOLET, GOLD, ROSE,
                   svg, t, defs, frame, title_row, diamond, load_data, arch_path, chamfer_path, curl,
                   flourish, medallion, text_width, wrap)

PROJECTS = [
    dict(slug="gapprobe", name="GapProbe", status="LIVE BETA", glyph="probe", accent=GOLD, url="https://gapprobe.com",
         desc="Live SaaS public beta on Vercel with separate dev/prod Supabase, versioned migrations and a health check. Hardened with Postgres RLS, an SSRF-safe fetcher and daily usage quotas.",
         stack="Next.js · TypeScript · Supabase · Vercel",
         metric="gapprobe.com · 229 Vitest · pgTAP RLS tests"),
    dict(slug="ecosentry", name="EcoSentry AI", status="SHIPPED", glyph="flame", accent=ROSE,
         desc="Wildfire-risk monitoring on GCP: GOES and Sentinel-2 imagery processed in Earth Engine, models trained on MODIS land cover and historical fire data.",
         stack="FastAPI · GCP · Earth Engine · scikit-learn",
         metric="satellite imagery to risk maps"),
    dict(slug="irama", name="iRAMA", status="LAB BUILD", glyph="road", accent=CYAN,
         desc="Road-safety reporting suite from the IIT Roorkee lab: a Flutter citizen app for hazard reports and a Next.js command dashboard over Firestore.",
         stack="Flutter · Dart · Next.js · Firebase",
         metric="citizen app + admin dashboard"),
    dict(slug="soundscope", name="Soundscope", status="SHIPPED", glyph="wave", accent=VIOLET,
         desc="Live audio visualizer for the Omarchy bar: a tiny spectrum in the bar, a full panel with bars/wave modes, L/R meters and a balance slider. Follows your theme.",
         stack="QML · Linux · Omarchy",
         metric="lives in my own desktop bar"),
    dict(slug="chainsentinel", name="ChainSentinel", status="BOUNTY WON", glyph="shield", accent=EMERALD,
         desc="ETHSF 2025 build: flags potentially malicious Ethereum wallets from on-chain behaviour, with risk-assessment workflows built by a 4-person team in 48 hours.",
         stack="Ethereum · AI · Web3",
         metric="sponsored security bounty"),
    dict(slug="concore", name="concore.jl", status="PROTOTYPE", glyph="nodes", accent=GOLD,
         desc="A native Julia reference implementation of the concore neuromodulation protocol, so Julia models and controllers can interface with the concore ecosystem.",
         stack="Julia · open source · protocol port",
         metric="sits beside my concore PRs"),
]


def glyph(kind, cx, cy, c):
    s = f'fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
    return {
        "probe": f'<circle cx="{cx-4}" cy="{cy-4}" r="13" {s}/><path d="M{cx+5} {cy+5} l12 12" {s}/>'
                 f'<path d="M{cx-11} {cy-4} h14 M{cx-4} {cy-11} v14" {s} opacity=".6"/>',
        "flame": f'<path d="M{cx} {cy-20} c10 10 14 16 14 24 a14 14 0 0 1 -28 0 c0 -7 4 -11 7 -15 c1 6 4 8 7 8 c-2 -6 -2 -11 0 -17z" {s}/>',
        "road": f'<path d="M{cx-8} {cy-20} L{cx-16} {cy+20} M{cx+8} {cy-20} L{cx+16} {cy+20}" {s}/>'
                f'<path d="M{cx} {cy-16} v6 M{cx} {cy-2} v6 M{cx} {cy+12} v6" {s}/>',
        "wave": "".join(f'<path d="M{cx-18+i*7} {cy+h} v{-2*h}" {s}>'
                        f'<animate attributeName="d" values="M{cx-18+i*7} {cy+h} v{-2*h};M{cx-18+i*7} {cy+3} v-6;M{cx-18+i*7} {cy+h} v{-2*h}" '
                        f'dur="{1.1+i*0.17:.2f}s" repeatCount="indefinite"/></path>' for i, h in enumerate([5, 11, 17, 8, 14, 6])),
        "shield": f'<path d="M{cx} {cy-20} l16 6 v10 c0 12 -8 19 -16 23 c-8 -4 -16 -11 -16 -23 v-10z" {s}/>'
                  f'<path d="M{cx-7} {cy} l5 5 l9 -10" {s}/>',
        "nodes": f'<circle cx="{cx-12}" cy="{cy+8}" r="5" {s}/><circle cx="{cx+12}" cy="{cy+8}" r="5" {s}/>'
                 f'<circle cx="{cx}" cy="{cy-12}" r="5" {s}/><path d="M{cx-9} {cy+4} L{cx-3} {cy-8} M{cx+9} {cy+4} L{cx+3} {cy-8} M{cx-7} {cy+8} h14" {s}/>',
    }[kind]


def card(p):
    """Gothic pointed-arch window: medallion glyph in the apex, centred serif text."""
    W, H, a = 590, 450, p["accent"]
    cx = W / 2
    arch = arch_path(12, 6, W - 24, H - 14, rise=150)
    inner = arch_path(24, 22, W - 48, H - 42, rise=140)
    b = [defs(f'<linearGradient id="sheen" x1="0" x2="1"><stop offset="0" stop-color="{a}" stop-opacity="0"/>'
              f'<stop offset=".5" stop-color="{a}" stop-opacity=".10"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></linearGradient>'
              f'<radialGradient id="apex" cx=".5" cy=".12" r=".6"><stop offset="0" stop-color="{a}" stop-opacity=".16"/>'
              f'<stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>'
              f'<clipPath id="cc"><path d="{arch}"/></clipPath>'),
         f'<path d="{arch}" fill="url(#pg)" stroke="{LINE}" stroke-width="1.5"/>',
         f'<path d="{arch}" fill="url(#apex)"/>',
         f'<path d="{inner}" fill="none" stroke="{a}" stroke-opacity=".35" stroke-width="1"/>']
    # tracery: thin rays from the apex
    for dx in (-150, -80, 80, 150):
        b.append(f'<path d="M{cx} 30 L{cx+dx} 150" stroke="{a}" stroke-opacity=".07" stroke-width="1"/>')
    b.append(f'<g clip-path="url(#cc)"><rect x="-300" y="0" width="240" height="{H}" fill="url(#sheen)" transform="skewX(-20)">'
             f'<animate attributeName="x" values="-300;{W+300}" dur="7s" begin="{sum(map(ord, p["slug"])) % 5}s" repeatCount="indefinite"/></rect></g>')
    b.append(medallion(cx, 100, 44, a, spin=36))
    b.append(glyph(p["glyph"], cx, 100, a))
    b.append(t(cx, 186, p["name"], 30, TEXT, "d", 700, "middle", 'letter-spacing="1.5"'))
    b.append(t(cx, 214, p["stack"], 19, a, "si", 500, "middle"))
    # status ribbon under the title
    sw = text_width(p["status"], 13, "d") + 40
    rib = (f"M{cx-sw/2} 230 H{cx+sw/2} l-8 10 l8 10 H{cx-sw/2} l8 -10z")
    b.append(f'<path d="{rib}" fill="{a}" fill-opacity=".12" stroke="{a}" stroke-opacity=".8"/>')
    b.append(t(cx, 245, p["status"], 13, a, "d", 700, "middle", 'letter-spacing="2"'))
    y = 288
    for ln in wrap(p["desc"], 19.5, W - 110, "s")[:4]:
        b.append(t(cx, y, ln, 19.5, STEEL, "s", 600, "middle")); y += 25
    b.append(flourish(cx, H - 52, 150, a))
    foot = p["metric"] + ("   ·   open" if p.get("url", True) else "")
    b.append(t(cx, H - 24, foot, 16, MUTED, "si", 500, "middle"))
    return svg(W, H, "".join(b), f'{p["name"]}: {p["desc"]}')


ARSENAL = [
    ("LANGUAGES", CYAN, [("Python-Dark", "Python"), ("TypeScript", "TypeScript"), ("Java-Dark", "Java"),
                         ("CPP", "C / C++"), ("Dart-Dark", "Dart"), ("PostgreSQL-Dark", "SQL")], []),
    ("FRAMEWORKS", VIOLET, [("React-Dark", "React"), ("NextJS-Dark", "Next.js"), ("Flutter-Dark", "Flutter"),
                            ("FastAPI", "FastAPI"), ("Firebase-Dark", "Firebase")], []),
    ("CLOUD & DEVOPS", EMERALD, [("GCP-Dark", "GCP"), ("Vercel-Dark", "Vercel"), ("Supabase-Dark", "Supabase"),
                                 ("Docker", "Docker"), ("GithubActions-Dark", "Actions"), ("Git", "Git"), ("Arch-Dark", "Arch")], []),
    ("AI & DATA", GOLD, [("TensorFlow-Dark", "TensorFlow"), ("ScikitLearn-Dark", "sklearn")],
     ["NumPy", "pandas", "NetworkX", "Earth Engine", "Claude Code"]),
    ("SECURITY & RELIABILITY", ROSE, [], ["Row-level security", "SSRF protection", "Usage quotas", "pytest", "Vitest", "pgTAP"]),
]


def icon(name, cx, cy, size, n, accent):
    """Skill icon set inside a round medallion (circle-clipped)."""
    raw = (ASSETS / "icons" / f"{name}.svg").read_text()
    raw = raw.replace('fill="#242938"', f'fill="{PANEL2}"')
    raw = re.sub(r'id="([^"]+)"', lambda m: f'id="i{n}_{m.group(1)}"', raw)
    raw = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#i{n}_{m.group(1)})', raw)
    raw = re.sub(r'href="#([^"]+)"', lambda m: f'href="#i{n}_{m.group(1)}"', raw)  # also xlink:href
    inner = raw[raw.index(">") + 1: raw.rindex("</svg>")]
    r = size / 2
    return (f'<clipPath id="ic{n}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<circle cx="{cx}" cy="{cy}" r="{r+5}" fill="none" stroke="{accent}" stroke-opacity=".55" stroke-width="1.2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r+9}" fill="none" stroke="{accent}" stroke-opacity=".18" stroke-dasharray="2 4"/>'
            f'<g clip-path="url(#ic{n})"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{PANEL2}"/>'
            f'<svg x="{cx-r*0.82}" y="{cy-r*0.82}" width="{size*0.82}" height="{size*0.82}" viewBox="28 28 200 200">{inner}</svg></g>')


def lozenge_chip(x, cy, label, accent, size=19):
    """Hexagonal 'lozenge' chip with italic serif text."""
    w = text_width(label, size, "si") + 40
    h = 34
    path = f"M{x} {cy} l12 {-h/2} H{x+w-12} l12 {h/2} l-12 {h/2} H{x+12} z"
    return (f'<path d="{path}" fill="{accent}" fill-opacity=".07" stroke="{accent}" stroke-opacity=".7"/>'
            + t(x + w / 2, cy + 6, label, size, TEXT, "si", 500, "middle")), w


def arsenal():
    W, rowh, top = 1200, 104, 130
    H = top + rowh * len(ARSENAL) + 96
    b = [defs(), frame(W, H, ROSE), title_row("ARSENAL", "the tools I reach for", ROSE, y=62)]
    n = 0
    for r, (label, acc, icons, chips) in enumerate(ARSENAL):
        y = top + r * rowh
        if r:
            b.append(f'<line x1="70" y1="{y}" x2="{W-70}" y2="{y}" stroke="{LINE}" stroke-dasharray="1 6" stroke-linecap="round"/>')
        b.append(diamond(62, y + 46, 6, acc))
        b.append(t(80, y + 52, label, 17, acc, "d", 700, extra='letter-spacing="1.5"'))
        x = 360
        for name, cap in icons:
            n += 1
            b.append(f'<g opacity="0"><title>{escape(cap)}</title>{icon(name, x + 26, y + 38, 46, n, acc)}'
                     f'<animate attributeName="opacity" from="0" to="1" dur=".6s" begin="{0.12*n:.2f}s" fill="freeze"/></g>')
            b.append(t(x + 26, y + 92, cap, 16, STEEL, "si", 500, "middle"))
            x += 98
        for chip in chips:
            svgc, w = lozenge_chip(x, y + 44, chip, acc)
            b.append(svgc); x += w + 10
    y = top + rowh * len(ARSENAL)
    b.append(flourish(W / 2, y + 14, 420, CYAN))
    b.append(t(W / 2, y + 58, "LeetCode 1441 max  ·  CodeChef 2-star, 1427 max", 21, TEXT, "si", 500, "middle"))
    return svg(W, H, "".join(b), "Skills: Python, TypeScript, Java, C/C++, Dart, SQL · React, Next.js, Flutter, FastAPI, Firebase · GCP, Vercel, Supabase, Docker, GitHub Actions · TensorFlow, scikit-learn")


def render(data):
    out = {f"cards/{p['slug']}.svg": card(p) for p in PROJECTS}
    out["arsenal.svg"] = arsenal()
    out.update(extras())
    return out


# ── vote banners + contact seals ────────────────────────────────────────────
VOTE_ACCENTS = [EMERALD, CYAN, ROSE, GOLD, VIOLET]


def vote_button(label, accent, i):
    """Swallowtail pennant: click to cast a vote."""
    tw = text_width(label, 21, "s")
    W, H = int(tw + 120), 62
    path = f"M2 6 H{W-2} l-18 {H/2-6} l18 {H/2-6} H2 z"
    b = [f'<path d="{path}" fill="{PANEL}" stroke="{accent}" stroke-width="1.6"/>',
         f'<path d="{path}" fill="{accent}" opacity="0"><animate attributeName="opacity" values="0;.14;0" dur="3.2s" begin="{i*0.7:.1f}s" repeatCount="indefinite"/></path>',
         f'<path d="M30 {H/2} l9 -9 l9 9 l-9 9z" fill="none" stroke="{accent}" stroke-width="1.8"/>',
         f'<path d="M34.5 {H/2} l3 3 l6 -7" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" opacity="0">'
         f'<animate attributeName="opacity" values="0;0;1;1;0" dur="3.2s" begin="{i*0.7:.1f}s" repeatCount="indefinite"/></path>',
         t(62, H / 2 + 7, label, 21, TEXT, "s", 600)]
    return svg(W, H, "".join(b), f"Vote: {label}")


def contact_button(kind, label, sub, accent):
    """Seal + banner: a round emblem with the handle on a ribbon."""
    W = int(text_width(sub, 19, "si") + 116); H = 72
    cx, cy = 36, 36
    ic = {"linkedin": f'<path d="M{cx-6} {cy-2} v10 M{cx-6} {cy-8} v.5 M{cx} {cy+8} v-10 M{cx} {cy-2} c0-4.5 8-4.5 8 0 v10" stroke="{accent}" stroke-width="2.2" fill="none" stroke-linecap="round"/>',
          "email": f'<rect x="{cx-11}" y="{cy-8}" width="22" height="16" rx="2" fill="none" stroke="{accent}" stroke-width="2"/>'
                   f'<path d="M{cx-10} {cy-6} l10 8 l10 -8" fill="none" stroke="{accent}" stroke-width="2"/>',
          "x": f'<path d="M{cx-9} {cy-9} L{cx+9} {cy+9} M{cx+9} {cy-9} L{cx-9} {cy+9}" stroke="{accent}" stroke-width="2.6" stroke-linecap="round"/>'}[kind]
    rib = f"M{cx+18} 14 H{W-2} l-14 22 l14 22 H{cx+18} z"
    b = [f'<path d="{rib}" fill="{PANEL}" stroke="{accent}" stroke-opacity=".75" stroke-width="1.4"/>',
         f'<circle cx="{cx}" cy="{cy}" r="33" fill="{PANEL2}" stroke="{accent}" stroke-width="1.6"/>',
         f'<circle cx="{cx}" cy="{cy}" r="28" fill="none" stroke="{accent}" stroke-opacity=".4" stroke-dasharray="2 3"/>', ic,
         t(cx + 42, 32, label, 12, accent, "d", 700, extra='letter-spacing="2"'),
         t(cx + 42, 52, sub, 19, TEXT, "si", 500)]
    return svg(W, H, "".join(b), f"{label}: {sub}")


X_HANDLES = ["lockedinvoid", "Titas94907343"]


def extras():
    import json
    out = {}
    poll = json.loads((ASSETS / "poll.json").read_text())
    for i, o in enumerate(poll["options"]):
        out[f"vote/{o['id']}.svg"] = vote_button(o["label"], VOTE_ACCENTS[i % len(VOTE_ACCENTS)], i)
    out["links/linkedin.svg"] = contact_button("linkedin", "LINKEDIN", "in/titas-ghosh7", CYAN)
    out["links/email.svg"] = contact_button("email", "EMAIL", "titas.ghosh7@gmail.com", GOLD)
    for h, acc in zip(X_HANDLES, [EMERALD, VIOLET]):
        out[f"links/x-{h.lower()}.svg"] = contact_button("x", "X", "@" + h, acc)
    return out
