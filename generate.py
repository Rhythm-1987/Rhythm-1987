#!/usr/bin/env python3
"""Builds dashboard.svg + project cards from live GitHub data.
Run by GitHub Actions daily (needs GH_TOKEN, USERNAME). MOCK=1 = fake data, preview only."""
import os, sys, json, random, datetime as dt, urllib.request
from textwrap import wrap
from xml.sax.saxutils import escape

# ============ EDIT ME ============
NAME, ROLE = "Rhythm", "B.Tech Bioinformatics Student"
TAGLINE = "Building reproducible genomic pipelines, structural modeling workflows and machine-learning tools for biological data discovery."
SKILLS = [("Programming", "Python · R · C · Java · JavaScript · Bash"),
          ("Sequence Analysis", "BLAST · Clustal Omega · EMBOSS · InterProScan"),
          ("Bio Databases", "NCBI · UniProt · PDB · KEGG · Pfam · ClinVar"),
          ("Structural Bio", "PyMOL · SCOP · CATH"),
          ("Molecular Bio Lab", "PCR · Gel electrophoresis · DNA/RNA extraction · Cloning"),
          ("Stats & ML", "Pandas · NumPy · Matplotlib · scikit-learn · DESeq2"),
          ("Web & Data", "HTML5 · CSS3 · Bootstrap · Flask · SQL · PL/SQL · REST"),
          ("Linux & Shell", "Linux · Bash scripting · grep · awk")]
# public repos only: (repo, short description)
FEATURED = [("cell-city", "Interactive educational visualization of cellular functions and biological information flow."),
            ("CogniTrack", "Five short cognitive tasks scored into an explainable dashboard, built with Flask. Biothon 2026 finalist.")]
ACHIEVEMENTS = [("Finalist, Biothon 2026", "National-level bio-hackathon · Team CogniTrack · Jul 2026"),
                ("1st place, Out of the Box", "eMUlate 2026, Marwadi University · Feb 2026"),
                ("2nd place, Codon Bingo", "eMUlate 2026, Marwadi University · Feb 2026")]
# (course, issuer, date)
CERTS = [("Data Fundamentals", "IBM SkillsBuild", "Nov 2026"),
         ("Information Technology Fundamentals", "IBM SkillsBuild", "Nov 2026"),
         ("Introduction to HTML", "Simplilearn SkillUp", "Oct 2026"),
         ("Introduction to Python", "Infosys Springboard", "Oct 2026"),
         ("Web Development for Beginners", "Simplilearn SkillUp", "Oct 2026"),
         ("The Metagenomics Revolution", "OpenLearn", "Oct 2026"),
         ("What Do Genes Do?", "OpenLearn", "Oct 2026"),
         ("What Is the Genome Made Of?", "OpenLearn", "Sep 2026"),
         ("Linux Essentials", "Cisco Networking Academy", "Apr 2026"),
         ("Gemini Certified Student", "Google for Education", "Feb 2026"),
         ("Data Science Mentorship Program", "Launched Global", "")]
COURSEWORK = [("Sem 1", "Fundamentals of Biology · Biological Databases · Computer Programming (C) · Calculus · Electronics & Instrumentation"),
              ("Sem 2", "Molecular Biology & rDNA Technology · Analytical Bioinformatics · Bash Scripting · OOP (Java) · Linear Algebra"),
              ("Sem 3", "Biomolecular Sequence & Structure Analysis · Data Structures · DBMS · Web Technology · Python · Probability & Statistics")]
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
    W, H = 1000, 626
    last = days[-371:]; total = sum(n for _, n in days[-365:]); active = sum(1 for _, n in days[-365:] if n)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{SANS}">',
         '<style>.tw{animation:tw 3.2s ease-in-out infinite}.pk{animation:pk 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}'
         '@keyframes tw{0%,100%{opacity:1}50%{opacity:.35}}@keyframes pk{0%,100%{transform:scale(1)}50%{transform:scale(1.8)}}</style>',
         '<defs><filter id="g" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
         '<filter id="g2" x="-120%" y="-120%" width="340%" height="340%"><feGaussianBlur stdDeviation="3.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
         '<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fd0ee" stop-opacity=".17"/><stop offset="1" stop-color="#9fd0ee" stop-opacity="0"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    # header
    o.append(f'<text x="40" y="62" fill="{IVORY}" font-weight="700" font-size="50" letter-spacing="-1">{escape(NAME)}<tspan dx="12" font-size="15" fill="{METAL}" font-weight="600" letter-spacing="0">@{escape(USER)}</tspan></text>')
    o.append(t(42, 88, ROLE, 15, IVORY, "600"))
    for i, ln in enumerate(wrap(TAGLINE, 74)[:2]): o.append(t(42, 110 + i*17, ln, 12.5, MUTED))
    for i, (v, l) in enumerate([(f"{total:,}", "CONTRIBS"), (f"{streak(days)}d", "STREAK"), (prs, "PRS"), (nrepos, "REPOS"), (stars, "STARS")]):
        x = 540 + i * 86
        if i: o.append(f'<line x1="{x-14}" y1="40" x2="{x-14}" y2="92" {HAIR}/>')
        o += [t(x, 74, v, 30, IVORY, "700"), t(x, 94, l, 10, MUTED, "600", ls=1.8)]
    o.append(f'<line x1="40" y1="140" x2="{W-40}" y2="140" {HAIR}/>')
    # skills (left) -- rows span the same height as the right panel
    for i, (k, v) in enumerate(SKILLS):
        y = 178 + i * 26.5
        o += [f'<rect x="40" y="{y-12}" width="3" height="15" fill="{METAL if i%2==0 else GREEN}"/>', t(54, y, k, 13.5, IVORY, "600"), t(206, y, v, 12, CHAMP)]
        if i < len(SKILLS) - 1: o.append(f'<line x1="40" y1="{y+9}" x2="625" y2="{y+9}" {HAIR}/>')
    o.append(f'<line x1="645" y1="160" x2="645" y2="372" {HAIR}/>')
    # velocity (right)
    RX0, RX1 = 668, 960
    months = []; c = dt.date.today().replace(day=1)
    for _ in range(12): months.append((c.year, c.month)); c = (c - dt.timedelta(1)).replace(day=1)
    months.reverse(); sums = [sum(n for d, n in days if (d.year, d.month) == m) for m in months]
    Y0, Y1 = 192, 244; mx = max(max(sums), 1)
    pts = [(RX0 + i*(RX1-RX0)/11, Y1 - (s/mx)*(Y1-Y0)) for i, s in enumerate(sums)]
    o += [t(RX0, 166, "12-MONTH VELOCITY", 11, METAL, "700", ls=2.2), t(RX1, 166, f"{active} active days", 10.5, MUTED, anchor="end")]
    p = smooth(pts); o += [f'<path d="{p} L{RX1},{Y1} L{RX0},{Y1} Z" fill="url(#a)"/>', f'<path d="{p}" fill="none" stroke="{MINT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>']
    k = sums.index(max(sums))
    if max(sums):
        o += [f'<circle class="pk" cx="{pts[k][0]:.1f}" cy="{pts[k][1]:.1f}" r="3" fill="#ffffff" filter="url(#g)"/>', t(pts[k][0], pts[k][1]-10, f"{sums[k]:,}", 10.5, IVORY, "600", "middle")]
    for i in (0, 5, 11): o.append(t(pts[i][0], 260, dt.date(months[i][0], months[i][1], 1).strftime("%b"), 10, MUTED, anchor="start" if i == 0 else "middle" if i == 5 else "end"))
    # composition
    o.append(t(RX0, 296, "CODE COMPOSITION", 11, METAL, "700", ls=2.2))
    tot = sum(langs.values()); cols = ["#6ec0ee", "#cde6f5", "#4f86c6", "#8fb4e8", "#5b6b80"]
    if tot:
        top = sorted(langs.items(), key=lambda kv: -kv[1]); rest = sum(v for _, v in top[4:]); items = top[:4] + ([("Other", rest)] if rest else [])
        x = RX0
        for i, (n, v) in enumerate(items):
            w = (RX1-RX0) * v / tot; o.append(f'<rect x="{x:.1f}" y="306" width="{max(w-2,1):.1f}" height="8" rx="2" fill="{cols[i]}"/>'); x += w
        for i, (n, v) in enumerate(items):
            lx, ly = RX0 + (i % 2) * 150, 334 + (i // 2) * 18
            o += [f'<circle cx="{lx+4}" cy="{ly-4}" r="3.5" fill="{cols[i]}"/>', t(lx+13, ly, f"{n} {100*v/tot:.1f}%", 11.5, CHAMP)]
    else: o.append(t(RX0, 334, "No language data yet", 11.5, MUTED))
    # tapestry
    o += [f'<line x1="40" y1="388" x2="{W-40}" y2="388" {HAIR}/>', t(40, 414, "CONTRIBUTION TAPESTRY  ·  53 WEEKS", 11, METAL, "700", ls=2.2)]
    nz = sorted(n for _, n in last if n); q = lambda f: nz[int(f * (len(nz)-1))] if nz else 1
    cuts = [q(.25), q(.5), q(.8)]; lv = lambda n: 0 if n == 0 else 1 + sum(n > c for c in cuts)
    fills = [DARK, "#3f6384", "#5aa6dc", "#b4dcf3", "#e8f6ff"]
    start = last[-1][0] - dt.timedelta(days=(last[-1][0].weekday() + 1) % 7 + 52 * 7); m = dict(last); pitch = 17.35; gy = 448
    lastm = None
    for wk in range(53):
        d = start + dt.timedelta(weeks=wk)
        if d.month != lastm and wk < 51: o.append(t(40 + wk*pitch, 436, d.strftime("%b"), 10, MUTED)); lastm = d.month
        for r in range(7):
            d = start + dt.timedelta(days=wk*7 + r)
            if d > last[-1][0]: continue
            n = m.get(d, 0); l = lv(n); x, y = 40 + wk*pitch, gy + r*pitch
            dl = (wk*7+r)*0.37 % 3.2; tw = f' class="tw" style="animation-delay:{dl:.2f}s"' if l >= 2 else ""
            o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="14.4" height="14.4" rx="3" fill="{fills[l]}"{tw}{" filter=\"url(#g2)\"" if l >= 3 else ""}/>')
            if l == 4: o.append(f'<rect class="tw" style="animation-delay:{dl:.2f}s" x="{x-5:.1f}" y="{y+6.6:.1f}" width="24.4" height="1.2" rx=".6" fill="#ffffff" fill-opacity=".85"/>')
    lx = 960 - 5*17 - 64
    o.append(t(lx, 414, "Less", 10, MUTED, anchor="end"))
    for i, f in enumerate(fills): o.append(f'<rect x="{lx+8+i*17}" y="404" width="12" height="12" rx="3" fill="{f}"/>')
    o.append(t(lx+8+5*17+4, 414, "More", 10, MUTED))
    o += [f'<line x1="40" y1="586" x2="{W-40}" y2="586" {HAIR}/>', t(40, 614, "PROJECTS", 11, METAL, "700", ls=2.2)]
    return "\n".join(o) + "</svg>"

def card(repo, desc, lang, stars):
    W, H = 1000, 62
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{SANS}">',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>', f'<rect x="40" y="10" width="3" height="38" fill="{GREEN}"/>',
         t(56, 26, repo, 16, IVORY, "700"), t(56, 46, wrap(desc, 105)[0], 12.5, CHAMP),
         t(W-40, 26, "OPEN REPO →", 10.5, METAL, "700", "end", 1.5), t(W-40, 46, f"{lang}  ·  ★ {stars}", 11.5, MUTED, anchor="end"),
         f'<line x1="40" y1="{H-1}" x2="{W-40}" y2="{H-1}" {HAIR}/>']
    return "\n".join(o) + "</svg>"

def credentials():
    W, H = 1000, 412
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{SANS}">',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>', t(40, 34, "ACHIEVEMENTS", 11, METAL, "700", ls=2.2)]
    for i, (k, v) in enumerate(ACHIEVEMENTS):
        y = 68 + i * 56
        o += [f'<rect x="40" y="{y-14}" width="3" height="38" fill="{METAL if i%2==0 else GREEN}"/>', t(56, y, k, 16, IVORY, "700"), t(56, y+20, v, 12, CHAMP)]
    o += [f'<line x1="450" y1="24" x2="450" y2="274" {HAIR}/>', t(474, 34, "COURSES & CERTIFICATIONS", 11, METAL, "700", ls=2.2)]
    for i, (k, who, when) in enumerate(CERTS):
        y = 62 + i * 21
        o += [t(474, y, k, 12.5, IVORY, "600"), t(884, y, who, 11.5, CHAMP, anchor="end"), t(960, y, when, 11, MUTED, anchor="end")]
    o += [f'<line x1="40" y1="292" x2="{W-40}" y2="292" {HAIR}/>', t(40, 318, "B.TECH COURSEWORK", 11, METAL, "700", ls=2.2)]
    for i, (k, v) in enumerate(COURSEWORK):
        o += [t(40, 346 + i*24, k, 12.5, IVORY, "600"), t(100, 346 + i*24, v, 12, CHAMP)]
    return "\n".join(o) + "</svg>"

def main():
    r = fetch(); days, prs, nrepos, stars, langs = r[:5]; star_map = r[5] if len(r) > 5 else {}
    out = lambda n, s: open(os.path.join(OUT, n), "w", encoding="utf-8").write(s)
    out("dashboard.svg", dashboard(days, prs, nrepos, stars, langs))
    for repo, desc in FEATURED:
        out(f"card-{repo}.svg", card(repo, desc, "JavaScript", star_map.get(repo, 0)))
    out("card-credentials.svg", credentials())  # card-* so the workflow commits it
    print("ok")
main()
