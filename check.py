#!/usr/bin/env python3
"""SEO/tracking checks over ./public. Run after build.py. Exits 1 on any problem."""
import collections, json, re, sys
from pathlib import Path

PUB = Path(__file__).resolve().parent / "public"
CITIES = ["medina", "brunswick", "wadsworth", "strongsville", "hinckley"]

pages = {}
for f in sorted(PUB.rglob("index.html")):
    rel = f.parent.relative_to(PUB).as_posix()
    pages["/" if rel == "." else "/" + rel] = f.read_text(encoding="utf-8")

problems, titles, descs = [], collections.Counter(), collections.Counter()
for p, h in pages.items():
    t = re.search(r"<title>(.*?)</title>", h).group(1)
    d = re.search(r'name="description" content="(.*?)"', h).group(1)
    titles[t] += 1; descs[d] += 1
    main = h.split("<main", 1)[1]
    if (n := len(re.findall(r"<h1", h))) != 1: problems.append(f"{p}: {n} h1")
    if "G-PQZFRCXT3E" not in h: problems.append(f"{p}: GA4 missing")
    if p == "/thank-you":
        if "noindex" not in h: problems.append("/thank-you not noindex")
        continue
    if not 110 <= len(d.replace("&amp;", "&")) <= 165: problems.append(f"{p}: description length {len(d)}")
    types = []
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        types.append(json.loads(j)["@type"])
    if p.startswith("/services/"):
        if not t.endswith("in Medina, OH | Oceanus Plumbing"): problems.append(f"{p}: title pattern")
        for need in ("Plumber", "Service", "FAQPage", "BreadcrumbList"):
            if need not in types: problems.append(f"{p}: missing {need} schema")
        for c in CITIES:
            if f'href="/service-areas/{c}"' not in main: problems.append(f"{p}: no link to {c}")
        if p.count("/") == 3 and f'href="{p.rsplit("/", 1)[0]}"' not in main:
            problems.append(f"{p}: no link back to hub")
    if p.startswith("/service-areas/"):
        if not re.fullmatch(r"Plumber in [A-Za-z ]+, OH \| Oceanus Plumbing", t): problems.append(f"{p}: title pattern")
        for need in ("Plumber", "FAQPage", "BreadcrumbList"):
            if need not in types: problems.append(f"{p}: missing {need} schema")
        for hub in ("/services/sump-pumps", "/services/water-heaters", "/services/sewer", "/services/drains",
                    "/services/emergency-plumbing", "/services/backflow-testing"):
            if f'href="{hub}"' not in main: problems.append(f"{p}: no link to {hub}")
        for c in CITIES:
            if f"/service-areas/{c}" != p and f'href="/service-areas/{c}"' not in main: problems.append(f"{p}: no link to {c}")
    print(f"{p:52} {t}")
for k, v in list(titles.items()) + list(descs.items()):
    if v > 1: problems.append(f"duplicate: {k}")
sm = (PUB / "sitemap.xml").read_text()
for p in pages:
    if p != "/thank-you" and f"oceanusohio.com{p if p != '/' else '/'}</loc>" not in sm:
        problems.append(f"{p}: not in sitemap")
if "oceanusohio.com/thank-you</loc>" in sm: problems.append("/thank-you in sitemap")
# every internal link must resolve to a built page, a redirect source, or an asset
REDIR = {l.split(",")[0] for l in (PUB.parent / "redirects.csv").read_text().splitlines()[1:]}
for p, h in pages.items():
    for href in set(re.findall(r'href="(/[^"#?]*)', h)):
        href = href.rstrip("/") or "/"
        if href in pages or href in REDIR or (PUB / href.lstrip("/")).is_file():
            continue
        problems.append(f"{p}: broken link {href}")
# titles should fit in search results
for p, h in pages.items():
    t = re.search(r"<title>(.*?)</title>", h).group(1).replace("&amp;", "&")
    if len(t) > 70 and p != "/thank-you": print(f"  note: long title ({len(t)}) {p}")
print(f"\n{len(pages)} pages checked. Problems: {problems or 'none'}")
sys.exit(1 if problems else 0)
