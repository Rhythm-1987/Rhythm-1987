#!/usr/bin/env python3
"""Builds dashboard.svg + project cards from live GitHub data.
Run by GitHub Actions daily (needs GH_TOKEN, USERNAME). MOCK=1 = fake data, preview only."""
import os, sys, json, random, datetime as dt, urllib.request
from textwrap import wrap
from xml.sax.saxutils import escape

# ============ EDIT ME ============
NAME, ROLE = "Rhythm", "Bioinformatics Student"
TAGLINE = "Exploring the intersection of biology and technology."
SKILLS = [("Programming", "Python · C · JavaScript"),
          ("Web", "HTML · CSS"),
          ("Data", "Data Science"),
          ("Interests", "Computational Biology · Genomics · Data Analysis")]
# public repos only: (repo, short description)
FEATURED = [("cell-city", "Interactive educational visualization of cellular functions and biological information flow."),
            ("CogniTrack", "Biothon 2026 hackathon project.")]
# =================================

USER = os.environ.get("USERNAME", "Rhythm-1987")
OUT = os.environ.get("OUT", ".")
BG, DARK = "#0d1117", "#252d37"
GREEN, MINT, GOLD, METAL, CHAMP, IVORY, MUTED = "#4f9fd6", "#d4ebf8", "#ffffff", "#7cc4ee", "#cfe0ee", "#f2f6f9", "#8b97a5"
HAIR = 'stroke="#ffffff" stroke-opacity=".09"'
SANS = "'Segoe UI',-apple-system,Helvetica,Arial,sans-serif"
Q = """query($u:String!){user(login:$u){
 contributionsCollection{totalPullRequestContributions
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
 repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:100){totalCount nodes{name isFork stargazerCount
  languages(first:6,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""

def fetch():
    if os.environ.get("MOCK"):
        random.seed(3); d0 = dt.date.today() - dt.timedelta(days=370); days = []
        for i in range(371):
            d = d0 + dt.timedelta(i); on = (i // 9) % 3 != 0
            n = random.choice([0, 0, 1, 2, 3, 5, 8, 12]) if on else 0
            days.append((d, n))
        return days, 14, 6, 2, {"JavaScript": 5200, "Python": 3100, "Java": 1800, "CSS": 900, "HTML": 600}
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": Q, "variables": {"u": USER}}).encode(),
                                 {"Authorization": "bearer " + os.environ["GH_TOKEN"], "Content-Type": "application/json"})
    u = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
    cc = u["contributionsCollection"]; cal = cc["contributionCalendar"]
    days = [(dt.date.fromisoformat(x["date"]), x["contributionCount"]) for w in cal["weeks"] for x in w["contributionDays"]]
    repos = [r for r in u["repositories"]["nodes"] if not r["isFork"]]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]: langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return days, cc["totalPullRequestContributions"], u["repositories"]["totalCount"], sum(r["stargazerCount"] for r in repos), langs, \
           {r["name"]: r["stargazerCount"] for r in repos}

def streak(days):
    today = dt.date.today(); m = dict(days); d = today if m.get(today, 0) else today - dt.timedelta(1); n = 0
    while m.get(d, 0): n += 1; d -= dt.timedelta(1)
    return n

def t(x, y, s, size=13, fill=IVORY, w="400", anchor="start", ls=0, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{escape(str(s))}</text>'

def smooth(pts):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i-1, 0)], pts[i], pts[i+1], pts[min(i+2, len(pts)-1)]
        c1 = (p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6); c2 = (p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d

def dashboard(days, prs, nrepos, stars, langs):
    W, H = 1000, 722
    last = days[-371:]; total = sum(n for _, n in days[-365:]); active = sum(1 for _, n in days[-365:] if n)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{SANS}">',
         '<style>.tw{animation:tw 3.2s ease-in-out infinite}.pk{animation:pk 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}'
         '@keyframes tw{0%,100%{opacity:1}50%{opacity:.35}}@keyframes pk{0%,100%{transform:scale(1)}50%{transform:scale(1.8)}}</style>',
         '<defs><filter id="g" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
         '<filter id="g2" x="-120%" y="-120%" width="340%" height="340%"><feGaussianBlur stdDeviation="3.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
         f'<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fd0ee" stop-opacity=".17"/><stop offset="1" stop-color="#9fd0ee" stop-opacity="0"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    # header
    o += [f'<text x="40" y="84" fill="{IVORY}" font-weight="700" font-size="60" letter-spacing="-1">{escape(NAME)}<tspan dx="14" font-size="16" fill="{METAL}" font-weight="600" letter-spacing="0">@{escape(USER)}</tspan></text>',
          t(42, 118, ROLE, 16, IVORY, "600"), t(42, 142, TAGLINE, 13, MUTED)]
    for i, (v, l) in enumerate([(f"{total:,}", "CONTRIBS"), (f"{streak(days)}d", "STREAK"), (prs, "PRS"), (nrepos, "REPOS"), (stars, "STARS")]):
        x = 500 + i * 97
        if i: o.append(f'<line x1="{x-14}" y1="56" x2="{x-14}" y2="112" {HAIR}/>')
        o += [t(x, 92, v, 34, IVORY, "700"), t(x, 112, l, 10.5, MUTED, "600", ls=2)]
    o.append(f'<line x1="40" y1="176" x2="{W-40}" y2="176" {HAIR}/>')
    # skills
    for i, (k, v) in enumerate(SKILLS):
        y = 232 + i * 56
        o += [f'<rect x="40" y="{y-19}" width="3" height="26" fill="{METAL if i%2==0 else GREEN}"/>', t(56, y, k, 17, IVORY, "600"), t(190, y-1, v, 13, CHAMP)]
        if i < len(SKILLS) - 1: o.append(f'<line x1="40" y1="{y+22}" x2="500" y2="{y+22}" {HAIR}/>')
    # velocity
    months = []; c = dt.date.today().replace(day=1)
    for _ in range(12): months.append((c.year, c.month)); c = (c - dt.timedelta(1)).replace(day=1)
    months.reverse(); sums = [sum(n for d, n in days if (d.year, d.month) == m) for m in months]
    X0, X1, Y0, Y1 = 540, 960, 240, 328; mx = max(max(sums), 1)
    pts = [(X0 + i*(X1-X0)/11, Y1 - (s/mx)*(Y1-Y0-14)) for i, s in enumerate(sums)]
    o += [t(540, 214, "12-MONTH VELOCITY", 12, METAL, "700", ls=2.5), t(960, 214, f"{active} active days", 11, MUTED, anchor="end")]
    p = smooth(pts); o += [f'<path d="{p} L{X1},{Y1} L{X0},{Y1} Z" fill="url(#a)"/>', f'<path d="{p}" fill="none" stroke="{MINT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>']
    k = sums.index(max(sums)); 
    if max(sums):
        o += [f'<circle class="pk" cx="{pts[k][0]:.1f}" cy="{pts[k][1]:.1f}" r="3" fill="#ffffff" filter="url(#g)"/>', t(pts[k][0], pts[k][1]-12, f"{sums[k]:,}", 11, IVORY, "600", "middle")]
    for i in (0, 5, 11): o.append(t(pts[i][0], 346, dt.date(months[i][0], months[i][1], 1).strftime("%b"), 10.5, MUTED, anchor="start" if i == 0 else "middle" if i == 5 else "end"))
    # composition
    o.append(t(540, 388, "CODE COMPOSITION", 12, METAL, "700", ls=2.5))
    tot = sum(langs.values()); cols = ["#6ec0ee", "#cde6f5", "#3aa57f", "#8a9ad8", "#6b7785"]
    if tot:
        top = sorted(langs.items(), key=lambda kv: -kv[1]); rest = sum(v for _, v in top[4:]); items = top[:4] + ([("Other", rest)] if rest else [])
        x = 540
        for i, (n, v) in enumerate(items):
            w = 420 * v / tot; o.append(f'<rect x="{x:.1f}" y="398" width="{max(w-2,1):.1f}" height="10" rx="2" fill="{cols[i]}"/>'); x += w
        for i, (n, v) in enumerate(items):
            lx, ly = 540 + (i % 3) * 140, 430 + (i // 3) * 20
            o += [f'<circle cx="{lx+4}" cy="{ly-4}" r="4" fill="{cols[i]}"/>', t(lx+14, ly, f"{n} {100*v/tot:.1f}%", 12, CHAMP)]
    else: o.append(t(540, 424, "No language data yet", 12, MUTED))
    # tapestry
    o += [f'<line x1="40" y1="470" x2="{W-40}" y2="470" {HAIR}/>', t(40, 504, "CONTRIBUTION TAPESTRY  ·  53 WEEKS", 12, METAL, "700", ls=2.5)]
    nz = sorted(n for _, n in last if n); q = lambda f: nz[int(f * (len(nz)-1))] if nz else 1
    cuts = [q(.25), q(.5), q(.8)]; lv = lambda n: 0 if n == 0 else 1 + sum(n > c for c in cuts)
    fills = [DARK, "#3f6384", "#5aa6dc", "#b4dcf3", "#fff1c4"]
    start = last[-1][0] - dt.timedelta(days=(last[-1][0].weekday() + 1) % 7 + 52 * 7); m = dict(last); pitch = 17.35; gy = 540
    lastm = None
    for wk in range(53):
        d = start + dt.timedelta(weeks=wk)
        if d.month != lastm and wk < 51: o.append(t(40 + wk*pitch, 528, d.strftime("%b"), 10.5, MUTED)); lastm = d.month
        for r in range(7):
            d = start + dt.timedelta(days=wk*7 + r)
            if d > last[-1][0]: continue
            n = m.get(d, 0); l = lv(n); x, y = 40 + wk*pitch, gy + r*pitch
            dl = (wk*7+r)*0.37 % 3.2; tw = f' class="tw" style="animation-delay:{dl:.2f}s"' if l >= 2 else ""
            o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="14.4" height="14.4" rx="3" fill="{fills[l]}"{tw}{" filter=\"url(#g2)\"" if l >= 3 else ""}/>')
            if l == 4: o.append(f'<rect class="tw" style="animation-delay:{dl:.2f}s" x="{x-5:.1f}" y="{y+6.6:.1f}" width="24.4" height="1.2" rx=".6" fill="#ffffff" fill-opacity=".85"/>')
    lx = 960 - 5*17 - 70
    o.append(t(lx, 504, "Less", 10.5, MUTED, anchor="end"))
    for i, f in enumerate(fills): o.append(f'<rect x="{lx+8+i*17}" y="494" width="12" height="12" rx="3" fill="{f}"/>')
    o.append(t(lx+8+5*17+4, 504, "More", 10.5, MUTED))
    o += [f'<line x1="40" y1="672" x2="{W-40}" y2="672" {HAIR}/>', t(40, 704, "PROJECTS", 12, METAL, "700", ls=2.5)]
    return "\n".join(o) + "</svg>"

def card(repo, desc, lang, stars):
    W, H = 1000, 100; lines = wrap(desc, 85)[:2]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{SANS}">',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>', f'<rect x="40" y="20" width="3" height="52" fill="{GREEN}"/>', t(56, 38, repo, 19, IVORY, "700")]
    o += [t(56, 62 + i*20, s, 13, CHAMP) for i, s in enumerate(lines)]
    o += [t(W-40, 38, "OPEN REPO →", 11, METAL, "700", "end", 1.5), t(W-40, 62, f"{lang}  ·  ★ {stars}", 12, MUTED, anchor="end"),
          f'<line x1="40" y1="{H-1}" x2="{W-40}" y2="{H-1}" {HAIR}/>']
    return "\n".join(o) + "</svg>"

def main():
    r = fetch(); days, prs, nrepos, stars, langs = r[:5]; star_map = r[5] if len(r) > 5 else {}
    out = lambda n, s: open(os.path.join(OUT, n), "w", encoding="utf-8").write(s)
    out("dashboard.svg", dashboard(days, prs, nrepos, stars, langs))
    for repo, desc in FEATURED:
        out(f"card-{repo}.svg", card(repo, desc, "JavaScript", star_map.get(repo, 0)))
    print("ok")
main()
