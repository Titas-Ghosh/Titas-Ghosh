"""Recount the COUNCIL poll from the vote issues themselves.

Run by .github/workflows/council.yml with issues.json produced by
`gh issue list --state all --search "council|vote| in:title" --json number,title,author,createdAt`.
Each GitHub account counts once: its FIRST valid vote. Because the tally is
rebuilt from all issues every run, a run that gets cancelled is corrected by
the next one. Writes assets/poll.json and prints a reply for ISSUE_NUMBER.
"""
import json, os, re, sys
from theme import ASSETS

poll_file = ASSETS / "poll.json"
poll = json.loads(poll_file.read_text())
ids = {o["id"]: o["label"] for o in poll["options"]}
PAT = re.compile(r"\s*council\|vote\|([a-z0-9-]{1,40})\s*")

issues = json.loads(open(sys.argv[1]).read()) if len(sys.argv) > 1 else []
first = {}
for i in sorted(issues, key=lambda i: (i.get("createdAt", ""), i.get("number", 0))):
    m = PAT.fullmatch(i.get("title", ""))
    user = ((i.get("author") or {}).get("login") or "")
    if m and m.group(1) in ids and re.fullmatch(r"[A-Za-z0-9-]{1,39}", user) and not user.endswith("[bot]"):
        first.setdefault(user, (m.group(1), i.get("number")))

poll["votes"] = {k: sum(1 for c, _ in first.values() if c == k) for k in ids}
poll["total"] = len(first)
poll.pop("voters", None)  # tally lives in the issues; keep the file small
new = json.dumps(poll, indent=1) + "\n"
if poll_file.read_text() != new:
    poll_file.write_text(new)

me = os.environ.get("ISSUE_USER", "")
num = int(os.environ.get("ISSUE_NUMBER", "0") or 0)
if me in first and first[me][1] == num:
    print(f"Counted: **{ids[first[me][0]]}**. {len(first)} people have voted so far. Thanks for joining the council!")
elif me in first:
    print(f"You'd already voted for **{ids[first[me][0]]}** (one vote per account), so this one isn't counted.")
else:
    print("That vote wasn't recognised. Use one of the vote links on the profile.")
