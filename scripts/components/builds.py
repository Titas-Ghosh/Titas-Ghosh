"""BUILDS (project cards), STACK (skills) and contact buttons — iron x terminal."""
import re
from xml.sax.saxutils import escape
from theme import (typed, ASSETS, BG, PLATE, BAR, STEEL, TEXT, MUTED, DIM, PHOS, AMBER, CYAN, RED,
                   svg, t, defs, plate, frame, title_row, scanlines, cursor, chevron, wrap, mono_width, load_data)

PROJECTS = [
    dict(slug="gapprobe", name="GAPPROBE", tag="[LIVE]", accent=PHOS,
         stack="next.js / typescript / supabase / vercel",
         desc="Live SaaS public beta at gapprobe.com. Postgres RLS, an SSRF-safe fetcher, daily quotas, 229 Vitest + pgTAP tests in CI."),
    dict(slug="ecosentry", name="ECOSENTRY AI", tag="[SHIPPED]", accent=AMBER,
         stack="fastapi / gcp / earth engine / sklearn",
         desc="Wildfire-risk monitoring from GOES and Sentinel-2 imagery, with models trained on MODIS land cover and fire history."),
    dict(slug="irama", name="iRAMA", tag="[LAB BUILD]", accent=CYAN,
         stack="flutter / dart / next.js / firebase",
         desc="Road-safety reporting suite from the IIT Roorkee lab: a Flutter citizen app plus a Next.js command dashboard."),
    dict(slug="soundscope", name="SOUNDSCOPE", tag="[SHIPPED]", accent=PHOS,
         stack="qml / linux / omarchy",
         desc="Live audio visualizer for the Omarchy bar: spectrum in the bar, bars/wave panel, L/R meters, a balance slider."),
    dict(slug="chainsentinel", name="CHAINSENTINEL", tag="[BOUNTY WON]", accent=AMBER,
         stack="ethereum / ai / web3",
         desc="ETHSF 2025 build: flags potentially malicious Ethereum wallets from on-chain behaviour. 4 people, 48 hours."),
    dict(slug="concore", name="CONCORE.JL", tag="[PROTOTYPE]", accent=CYAN,
         stack="julia / open source",
         desc="A native Julia port of the concore protocol, so Julia models and controllers can plug into concore studies."),
]


def card(p):
    W, H, a = 590, 330, p["accent"]
    x, y, w, h = 2, 2, W - 14, H - 14
    b = [defs(), plate(x, y, w, h, a, f"~/builds/{p['slug']}", p["tag"])]
    b.append(t(28, 98, p["name"], 38, TEXT, "h"))
    b.append(t(28, 134, "$ cat stack", 17, DIM, weight=700))
    b.append(t(28, 160, p["stack"], 18, a, weight=700, extra='filter="url(#glow)"'))
    yy = 200
    for ln in wrap(p["desc"], 18, w - 56)[:4]:
        b.append(t(28, yy, ln, 18, TEXT)); yy += 26
    cmd = f"$ open ./{p['slug']}"
    b.append(t(28, h - 18, cmd, 18, a, weight=700, extra='filter="url(#glow)"'))
    b.append(cursor(28 + mono_width(cmd, 18) + 8, h - 33, 10, 19, a))
    b.append(scanlines(W, H))
    return svg(W, H, "".join(b), f'{p["name"]}: {p["desc"]}')


STACK = [
    ("languages/", PHOS, [("Python-Dark", "python"), ("TypeScript", "typescript"), ("Java-Dark", "java"),
                          ("CPP", "c / c++"), ("Dart-Dark", "dart"), ("PostgreSQL-Dark", "sql")], []),
    ("frameworks/", AMBER, [("React-Dark", "react"), ("NextJS-Dark", "next.js"), ("Flutter-Dark", "flutter"),
                            ("FastAPI", "fastapi"), ("Firebase-Dark", "firebase")], []),
    ("cloud-devops/", CYAN, [("GCP-Dark", "gcp"), ("Vercel-Dark", "vercel"), ("Supabase-Dark", "supabase"),
                             ("Docker", "docker"), ("GithubActions-Dark", "actions"), ("Git", "git"), ("Arch-Dark", "arch")], []),
    ("ai-data/", PHOS, [("TensorFlow-Dark", "tensorflow"), ("ScikitLearn-Dark", "sklearn")],
     ["numpy", "pandas", "networkx", "earth-engine", "claude-code"]),
    ("quality/", AMBER, [], ["row-level-security", "ssrf-protection", "usage-quotas", "pytest", "vitest", "pgtap"]),
]


def icon(name, x, y, size, n, accent):
    """Skill icon inside a square BAR well with a steel border."""
    raw = (ASSETS / "icons" / f"{name}.svg").read_text()
    raw = raw.replace('fill="#242938"', f'fill="{BAR}"')
    raw = re.sub(r'id="([^"]+)"', lambda m: f'id="i{n}_{m.group(1)}"', raw)
    raw = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#i{n}_{m.group(1)})', raw)
    raw = re.sub(r'href="#([^"]+)"', lambda m: f'href="#i{n}_{m.group(1)}"', raw)  # also xlink:href
    inner = raw[raw.index(">") + 1: raw.rindex("</svg>")]
    return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="{BAR}" stroke="{STEEL}" stroke-width="2"/>'
            f'<svg x="{x+6}" y="{y+6}" width="{size-12}" height="{size-12}" viewBox="16 16 224 224">{inner}</svg>')


def chip(x, cy, label, accent):
    w = mono_width(label, 17) + 28
    return (f'<rect x="{x}" y="{cy-17}" width="{w:.0f}" height="34" fill="{BAR}" stroke="{accent}" stroke-width="2"/>'
            + t(x + 14, cy + 6, label, 17, accent, weight=700)), w


def arsenal():
    W, rowh, top = 1200, 100, 140
    H = top + rowh * len(STACK) + 90
    b = [defs(), frame(W, H, AMBER, title="tty5 :: ~/stack", tag="ls -la"), title_row("STACK", "stack", AMBER, y=112)]
    n = 0
    for r, (label, acc, icons, chips) in enumerate(STACK):
        y = top + r * rowh
        b.append(f'<line x1="28" y1="{y}" x2="{W-40}" y2="{y}" stroke="{STEEL}" stroke-opacity=".35" stroke-dasharray="2 6"/>')
        b.append(chevron(36, y + 46, 7, acc) + t(54, y + 53, label, 19, acc, weight=700, extra='filter="url(#glow)"'))
        x = 300
        for name, cap in icons:
            n += 1
            b.append(f'<g opacity="0"><title>{escape(cap)}</title>{icon(name, x, y + 12, 54, n, acc)}'
                     f'<animate attributeName="opacity" from="0" to="1" dur=".01s" begin="{0.08*n:.2f}s" fill="freeze"/></g>')
            b.append(t(x + 27, y + 88, cap, 14, STEEL, anchor="middle"))
            x += 96
        for c in chips:
            s, w = chip(x, y + 44, c, acc)
            b.append(s); x += w + 10
    y = top + rowh * len(STACK)
    b.append(f'<line x1="28" y1="{y}" x2="{W-40}" y2="{y}" stroke="{STEEL}" stroke-opacity=".35" stroke-dasharray="2 6"/>')
    b.append(t(36, y + 50, "$ cat ratings", 19, DIM, weight=700))
    b.append(t(300, y + 50, "leetcode 1441 max  //  codechef 2-star, 1427 max", 20, TEXT))
    b.append(scanlines(W, H))
    return svg(W, H, "".join(b), "Stack: Python, TypeScript, Java, C/C++, Dart, SQL · React, Next.js, Flutter, FastAPI, Firebase · GCP, Vercel, Supabase, Docker, GitHub Actions · TensorFlow, scikit-learn")


def contact_button(label, sub, accent):
    W = int(mono_width(sub, 17) + mono_width(label, 15) + 92); H = 62
    b = [plate(2, 2, W - 10, H - 10, accent, off=6),
         chevron(20, 28, 7, accent),
         t(38, 34, label, 15, accent, weight=700),
         t(38 + mono_width(label, 15) + 14, 34, sub, 17, TEXT)]
    return svg(W, H, "".join(b), f"{label}: {sub}")


MOTTO = "Destiny is just a PR I haven't merged yet."


def motto():
    """Slim strip above the header: the quote types itself out first, in italic phosphor."""
    W, H = 1200, 124
    b = [defs(), f'<rect x="2" y="2" width="{W-4}" height="{H-4}" fill="{BAR}" stroke="{STEEL}" stroke-width="3"/>',
         t(30, 40, "$ cat ~/.motto", 18, DIM, weight=700)]
    q, done = typed(30, 92, '"' + MOTTO + '"', 38, PHOS, begin=0.4, cps=22, cls="mi", uid="motto")
    b.append(q)
    end_x = 30 + mono_width('"' + MOTTO + '"', 38) + 10
    b.append(f'<g opacity="0">{cursor(end_x, 64, 18, 36, AMBER)}'
             f'<set attributeName="opacity" to="1" begin="{done:.2f}s"/></g>')
    b.append(t(W - 30, 40, "-- titas", 18, AMBER, weight=700, anchor="end"))
    b.append(scanlines(W, H))
    return svg(W, H, "".join(b), MOTTO)


X_HANDLES = ["lockedinvoid", "Titas94907343"]


def render(data):
    out = {f"cards/{p['slug']}.svg": card(p) for p in PROJECTS}
    out["arsenal.svg"] = arsenal()
    out["motto.svg"] = motto()
    out["links/linkedin.svg"] = contact_button("linkedin", "in/titas-ghosh7", PHOS)
    out["links/email.svg"] = contact_button("mail", "titas.ghosh7@gmail.com", AMBER)
    for h, acc in zip(X_HANDLES, [PHOS, CYAN]):
        out[f"links/x-{h.lower()}.svg"] = contact_button("x", "@" + h, acc)
    return out


if __name__ == "__main__":
    for path, s in render(load_data()).items():
        f = ASSETS / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s)
