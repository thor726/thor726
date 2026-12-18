#!/usr/bin/env python3
"""Generate assets/stats.svg from the GitHub API. No third-party widgets."""
import json, os, urllib.request
from collections import Counter

TOKEN = os.environ.get("GITHUB_TOKEN", "")
USER = "thor726"

def api(path, data=None):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps(data).encode() if data else None,
        headers={"Accept": "application/vnd.github+json",
                 **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

repos = api(f"/users/{USER}/repos?per_page=100&type=owner")
stars = sum(r["stargazers_count"] for r in repos)
langs = Counter(r["language"] for r in repos if r["language"]).most_common(4)
q = """query($login:String!){user(login:$login){contributionsCollection{
  contributionCalendar{totalContributions} totalCommitContributions
  totalPullRequestContributions}}}"""
c = api("/graphql", {"query": q, "variables": {"login": USER}})["data"]["user"]["contributionsCollection"]
total = c["contributionCalendar"]["totalContributions"]
commits, prs = c["totalCommitContributions"], c["totalPullRequestContributions"]

cards = [(f"{total:,}", "contributions · 12 mo"), (f"{commits:,}", "commits"),
         (f"{prs:,}", "pull requests"), (f"{len(repos)}", "public repos"),
         (f"{stars}", "stars earned")]
lang_line = " · ".join(f"{n} ×{v}" for n, v in langs)

cells = ""
for i, (num, label) in enumerate(cards):
    x = 40 + i * 224
    cells += (f'<rect x="{x}" y="58" width="200" height="104" rx="14" fill="#12101f" stroke="#2a2450"/>'
              f'<text x="{x+100}" y="112" font-size="42" font-weight="800" fill="#c8f169" text-anchor="middle">{num}</text>'
              f'<text x="{x+100}" y="142" font-size="16" fill="#a79fd1" text-anchor="middle">{label}</text>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="230" viewBox="0 0 1200 230" role="img" aria-label="GitHub stats for {USER}">
<rect width="1200" height="230" rx="18" fill="#0a0a12"/>
<style>text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}</style>
<text x="40" y="40" font-size="19" letter-spacing="4" fill="#8b7cf6">// GITHUB — LIVE FROM THE API, UPDATED DAILY</text>
{cells}
<text x="40" y="202" font-size="18" fill="#c9c2ec">Top languages in public repos: {lang_line}</text>
</svg>
'''
os.makedirs("assets", exist_ok=True)
open("assets/stats.svg", "w").write(svg)
print(total, commits, prs, len(repos), stars, lang_line)
