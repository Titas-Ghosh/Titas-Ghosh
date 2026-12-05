#!/usr/bin/env python3
"""Draw every graphic on the profile from assets/data.json (+ assets/poll.json).

    python scripts/fetch.py      # refresh data.json from the GitHub API (needs GITHUB_TOKEN)
    python scripts/generate.py   # redraw all SVGs
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "components"))
from theme import ASSETS, load_data
import builds, chrome, interludes, records, terminal


def main():
    data = load_data()
    n = 0
    for mod in (chrome, terminal, records, builds, interludes):
        for path, text in mod.render(data).items():
            f = ASSETS / path
            f.parent.mkdir(parents=True, exist_ok=True)
            if not f.exists() or f.read_text() != text:
                f.write_text(text)
            n += 1
    print(f"{n} graphics drawn")
    write_pr_table(data)


def write_pr_table(data):
    """Rewrite the collapsible PR list in README.md between the PRS markers."""
    readme = Path(__file__).resolve().parent.parent / "README.md"
    text = readme.read_text()
    start, end = "<!--PRS:START-->", "<!--PRS:END-->"
    if start not in text or end not in text:
        return
    login = data["login"].lower()
    rows = ["| | Project | Pull request | Date |", "|:-:|---|---|---|"]
    for p in data["prs"]:
        if p["repo"].split("/")[0].lower() == login:
            continue
        icon = "🟢 merged" if p["merged_at"] else ("🟡 open" if p["state"] == "open" else "⚪ closed")
        title = (p["title"].replace("|", "\\|").replace("<", "&lt;")
                 .replace("[", "\\[").replace("]", "\\]").strip())
        rows.append(f"| {icon} | `{p['repo']}` | [#{p['number']}]({p['url']}) {title} | {p['merged_at'] or p['created_at']} |")
    block = start + "\n" + "\n".join(rows) + "\n" + end
    new = text[:text.index(start)] + block + text[text.index(end) + len(end):]
    if new != text:
        readme.write_text(new)


if __name__ == "__main__":
    main()
