"""Pull live profile data from the GitHub GraphQL API into assets/data.json.

Needs GITHUB_TOKEN (the Actions token is enough: everything read here is public).
On any failure the previous data.json is kept, so the graphics never break.
"""
import datetime as dt, json, os, sys, urllib.request
from theme import ASSETS

LOGIN = os.environ.get("GH_LOGIN", "Titas-Ghosh")
API = "https://api.github.com/graphql"

PROFILE_Q = """query($login:String!,$from:DateTime!,$to:DateTime!,$yfrom:DateTime!){
 user(login:$login){
  createdAt
  followers{totalCount}
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){nodes{isFork stargazerCount
    languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
  calendar:contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions
    weeks{contributionDays{date contributionCount}}}}
  year:contributionsCollection(from:$yfrom,to:$to){totalCommitContributions}
 }}"""

PRS_Q = """query($q:String!,$after:String){search(query:$q,type:ISSUE,first:100,after:$after){
 pageInfo{hasNextPage endCursor}
 nodes{... on PullRequest{number title state url createdAt mergedAt repository{nameWithOwner}}}}}"""


def gql(token, query, variables):
    req = urllib.request.Request(API, data=json.dumps({"query": query, "variables": variables}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    body = json.load(urllib.request.urlopen(req, timeout=30))
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def fetch(token):
    now = dt.datetime.now(dt.timezone.utc)
    frm = now - dt.timedelta(days=365)
    yfrom = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    u = gql(token, PROFILE_Q, {"login": LOGIN, "from": frm.isoformat(), "to": now.isoformat(),
                               "yfrom": yfrom.isoformat()})["user"]
    prs, after = [], None
    while True:
        s = gql(token, PRS_Q, {"q": f"author:{LOGIN} type:pr sort:created-desc", "after": after})["search"]
        prs += [n for n in s["nodes"] if n]
        if not s["pageInfo"]["hasNextPage"] or len(prs) >= 500:
            break
        after = s["pageInfo"]["endCursor"]

    own = [r for r in u["repositories"]["nodes"] if not r["isFork"]]
    langs = {}
    for r in own:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    cal = [[d["date"], d["contributionCount"]]
           for w in u["calendar"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    P = [dict(repo=p["repository"]["nameWithOwner"], number=p["number"], title=p["title"],
              state="open" if p["state"] == "OPEN" else "closed",
              merged_at=(p["mergedAt"] or "")[:10] or None, created_at=p["createdAt"][:10], url=p["url"])
         for p in prs]
    ext = [p for p in P if p["repo"].split("/")[0].lower() != LOGIN.lower()]
    return dict(
        login=LOGIN, synced=now.strftime("%Y-%m-%d %H:%M UTC"), year=now.year, created_at=u["createdAt"][:10],
        stats=dict(repos=len(own), stars=sum(r["stargazerCount"] for r in own),
                   followers=u["followers"]["totalCount"],
                   contributions_last_year=u["calendar"]["contributionCalendar"]["totalContributions"],
                   commits_year=u["year"]["totalCommitContributions"],
                   prs_total=len(ext), prs_merged=sum(1 for p in ext if p["merged_at"]),
                   prs_open=sum(1 for p in ext if p["state"] == "open"),
                   orgs=len({p["repo"].split("/")[0].lower() for p in ext if p["merged_at"]}),
                   languages=langs),
        calendar=cal, prs=P)


def main():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("no GITHUB_TOKEN: keeping existing data.json"); return
    try:
        data = fetch(token)
    except Exception as err:
        print("fetch failed, keeping existing data.json:", err, file=sys.stderr); return
    (ASSETS / "data.json").write_text(json.dumps(data, indent=1) + "\n")
    s = data["stats"]
    print(f"synced: {s['contributions_last_year']} contributions, {s['prs_merged']}/{s['prs_total']} PRs merged")


if __name__ == "__main__":
    main()
