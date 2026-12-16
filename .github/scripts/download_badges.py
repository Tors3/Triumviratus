"""Download counts of the releases, written as shields.io endpoint badges (16/12/2026).

GitHub counts the downloads of a release only while the release exists. Removed releases (the dated pre-releases)
keep their last count in .github/downloads_archived.json, under the release they led to; this script adds them to
that release's badge and to the total. Every run also keeps the highest count ever seen of each release in
<out_dir>/seen.json (the badges branch), so a release removed without an entry in downloads_archived.json still
keeps its last count, and no badge ever goes down.

Usage: python3 download_badges.py <out_dir>   (GH_TOKEN and GITHUB_REPOSITORY from the workflow)
Writes <out_dir>/total.json and <out_dir>/<tag>.json for every release.
"""
import json
import os
import sys
import urllib.request

out = sys.argv[1]
repo = os.environ.get("GITHUB_REPOSITORY", "Tors3/Triumviratus")
token = os.environ.get("GH_TOKEN", "")
here = os.path.dirname(os.path.abspath(__file__))
archived = json.load(open(os.path.join(here, "..", "downloads_archived.json"), encoding="utf-8"))


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


counts = {}
page = 1
while True:
    rels = get(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}")
    if not rels:
        break
    for r in rels:
        if r.get("draft"):
            continue
        counts[r["tag_name"]] = sum(a["download_count"] for a in r["assets"])
    page += 1

seen_path = os.path.join(out, "seen.json")
seen = json.load(open(seen_path, encoding="utf-8")) if os.path.exists(seen_path) else {}
for tag, n in counts.items():
    seen[tag] = max(seen.get(tag, 0), n)
os.makedirs(out, exist_ok=True)
with open(seen_path, "w", encoding="utf-8") as f:
    json.dump(seen, f, indent=1, sort_keys=True)

# A removed release listed in downloads_archived.json is counted under the release it led to, not twice.
moved = {old for removed in archived.values() for old in removed}
counts = {tag: n for tag, n in seen.items() if tag not in moved}
for tag, removed in archived.items():
    counts[tag] = counts.get(tag, 0) + sum(removed.values())


def badge(name, label, n):
    with open(os.path.join(out, name + ".json"), "w", encoding="utf-8") as f:
        json.dump({"schemaVersion": 1, "label": label, "message": f"{n:,}", "color": "blue"}, f)


total = sum(counts.values())
badge("total", "downloads", total)
for tag, n in counts.items():
    badge(tag, tag, n)
print(f"total {total}")
for tag, n in sorted(counts.items()):
    print(f"{tag} {n}")
