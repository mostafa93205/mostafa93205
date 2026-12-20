"""
Builds self-hosted GitHub stats cards (no third-party card services).
Run by .github/workflows/profile.yml:  python scripts/stats.py <user> <out_dir>
Needs GITHUB_TOKEN in the environment.
"""
import json
import os
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path
from xml.sax.saxutils import escape as esc

USER = sys.argv[1] if len(sys.argv) > 1 else "mostafa93205"
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "dist")
OUT.mkdir(parents=True, exist_ok=True)

# MUST identity: navy #071D59 + university green #079E4A (same values as generate.py)
THEMES = {
    "light": dict(BG1="#ffffff", BG2="#f4f6fa", BORDER="#dfe5ee", TEXT="#071D59", MUTED="#5a6a8a",
                  TEAL="#079E4A", SKY="#1d4ed8", INDIGO="#071D59", AMBER="#0b7a3e",
                  LANG=["#071D59", "#079E4A", "#1d4ed8", "#5cc98b", "#7f9cf5", "#aab6cc"]),
    "dark": dict(BG1="#05133b", BG2="#071D59", BORDER="#1c3576", TEXT="#f2f5fc", MUTED="#a3b2d4",
                 TEAL="#16b35c", SKY="#6b9bff", INDIGO="#9db6ff", AMBER="#4fd08a",
                 LANG=["#16b35c", "#6b9bff", "#4fd08a", "#9db6ff", "#2f6fdc", "#5b6b8c"]),
}
FONT = "Inter, 'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""


def gql():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def streaks(days):
    counts = {d["date"]: d["contributionCount"] for w in days for d in w["contributionDays"]}
    ordered = sorted(counts)
    longest = run = 0
    for d in ordered:
        run = run + 1 if counts[d] else 0
        longest = max(longest, run)
    cur, day = 0, date.fromisoformat(ordered[-1])
    if counts.get(day.isoformat(), 0) == 0:  # today not counted yet
        day -= timedelta(days=1)
    while counts.get(day.isoformat(), 0):
        cur += 1
        day -= timedelta(days=1)
    return cur, longest


def frame(w, h, accent, body, extra_css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
<style>
text{{font-family:{FONT};}}
@keyframes fadeUp{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:translateY(0)}}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
.fu{{opacity:0;animation:fadeUp .7s ease forwards}}
{extra_css}
</style>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<clipPath id="clip"><rect width="{w}" height="{h}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="3" fill="{accent}"/></g>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="15.5" stroke="{BORDER}"/>
{body}
</svg>"""


def fmt(n):
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}"


def stats_card(u):
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    cur, longest = streaks(cal["weeks"])
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    tiles = [
        ("Contributions", "past year", cal["totalContributions"], TEAL),
        ("Current streak", f"longest {longest} days", cur, SKY),
        ("Commits", "past year", cc["totalCommitContributions"], INDIGO),
        ("Repositories", f"{fmt(stars)} stars earned", u["repositories"]["totalCount"], AMBER),
        ("Pull requests", "all time", u["pullRequests"]["totalCount"], TEAL),
        ("Followers", "on GitHub", u["followers"]["totalCount"], SKY),
    ]
    w, h = 410, 230
    body = f'<text x="26" y="40" font-size="12" font-weight="700" letter-spacing="2" fill="{TEAL}">GITHUB STATS</text>'
    for i, (label, sub, val, c) in enumerate(tiles):
        col, row = i % 2, i // 2
        x, y = 26 + col * 186, 58 + row * 56
        body += (f'<g class="fu" style="animation-delay:{.1+i*.1:.1f}s">'
                 f'<rect x="{x}" y="{y}" width="174" height="46" rx="10" fill="{c}" fill-opacity=".07" stroke="{c}" stroke-opacity=".3"/>'
                 f'<text x="{x+14}" y="{y+29}" font-size="20" font-weight="800" fill="{TEXT}">{fmt(val)}</text>'
                 f'<text x="{x+160}" y="{y+20}" text-anchor="end" font-size="11.5" font-weight="600" fill="{c}">{label}</text>'
                 f'<text x="{x+160}" y="{y+36}" text-anchor="end" font-size="10.5" fill="{MUTED}">{esc(sub)}</text></g>')
    return frame(w, h, TEAL, body)


def languages_card(u):
    totals = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            size = totals.get(n, 0)
            totals[n] = size + e["size"]
    ranked = sorted(totals.items(), key=lambda kv: -kv[1])[:6]
    top = [(n, (sz, LANG[i])) for i, (n, sz) in enumerate(ranked)]
    whole = sum(v[0] for _, v in top) or 1
    w, h = 410, 230
    body = f'<text x="26" y="40" font-size="12" font-weight="700" letter-spacing="2" fill="{SKY}">TOP LANGUAGES</text>'
    body += '<clipPath id="bar"><rect x="26" y="58" width="358" height="12" rx="6"/></clipPath>'
    body += f'<g clip-path="url(#bar)" style="transform-origin:26px 0;animation:grow 1.2s ease forwards"><rect x="26" y="58" width="358" height="12" fill="{BORDER}"/>'
    x = 26.0
    for name, (size, color) in top:
        bw = 358 * size / whole
        body += f'<rect x="{x:.1f}" y="58" width="{bw+.5:.1f}" height="12" fill="{color}"/>'
        x += bw
    body += "</g>"
    if not top:
        body += f'<text x="26" y="110" font-size="13" fill="{MUTED}">No public code yet.</text>'
    for i, (name, (size, color)) in enumerate(top):
        col, row = i % 2, i // 2
        lx, ly = 26 + col * 186, 104 + row * 40
        body += (f'<g class="fu" style="animation-delay:{.3+i*.1:.1f}s"><circle cx="{lx+6}" cy="{ly-4}" r="6" fill="{color}"/>'
                 f'<text x="{lx+20}" y="{ly}" font-size="13.5" font-weight="600" fill="{TEXT}">{esc(name)}</text>'
                 f'<text x="{lx+170}" y="{ly}" text-anchor="end" font-size="12" fill="{MUTED}">{size/whole*100:.1f}%</text></g>')
    return frame(w, h, SKY, body)


user = gql()
for theme, colours in THEMES.items():
    globals().update(colours)
    (OUT / f"stats-{theme}.svg").write_text(stats_card(user), encoding="utf-8")
    (OUT / f"languages-{theme}.svg").write_text(languages_card(user), encoding="utf-8")
print("stats and languages cards (light + dark) written to", OUT)
