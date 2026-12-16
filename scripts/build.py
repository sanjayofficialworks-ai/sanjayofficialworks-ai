#!/usr/bin/env python3
"""Builds every SVG plate used by the profile README.

Run:  python scripts/build.py
With GITHUB_TOKEN set, assets/activity.svg is drawn from your real
contribution calendar (GitHub GraphQL); without it, a seeded demo grid.
Edit the CONFIG block below to change text, stats and repositories.
"""
import json, math, os, random, sys, urllib.request
from xml.sax.saxutils import escape

# ───────────────────────────── CONFIG ─────────────────────────────
LOGIN = "sanjayofficialworks-ai"
LINKEDIN = "sanjay-gangadharam-s"
NAME_1, NAME_2 = "Sanjay", "Gangadharam"
STATS = {"repos": "8 Public", "stars": "4 Total"}
REPOS = [
    dict(plate="I", lang="Jupyter Notebook", color="#e8553f", name="predictive-maintance",
         stars=3, forks=1,
         desc="Predicts machine failure from live sensor readings (temperature, speed, "
              "torque, tool wear) so factories can fix equipment before it breaks."),
    dict(plate="II", lang="Systems · Caching", color="#6ea8fe", name="CacheForge",
         stars=1, forks=0,
         desc="A Redis-inspired in-memory cache built from scratch: TTL expiration, LRU "
              "eviction, thread-safe operations, an HTTP API and container deployment."),
    dict(plate="III", lang="Python", color="#4fbf8f", name="Energy-Load-Forecasting",
         stars=0, forks=0,
         desc="Forecasts hourly electricity demand for the PJM East region from historical "
              "consumption data and engineered time-series features."),
    dict(plate="IV", lang="Python", color="#e0a84a", name="hpp",
         stars=0, forks=0,
         desc="End-to-end ML pipeline that predicts house sale prices on the Ames Housing "
              "dataset, orchestrated with ZenML and tracked in MLflow."),
]
STACK = [
    ("LANGUAGES", ["Python", "C", "SQL"]),
    ("BACKEND", ["FastAPI", "Flask", "Pydantic", "SQLAlchemy", "REST", "Microservices"]),
    ("DATA ENGINES", ["Pandas", "Polars", "NumPy", "DuckDB", "DataFusion", "Delta Lake"]),
    ("STORES", ["PostgreSQL", "MySQL", "Redis", "Qdrant", "ArangoDB"]),
    ("AI / RAG", ["LangChain", "scikit-learn", "BM25", "TF-IDF", "RRF", "Cross-encoders", "RAGAS"]),
    ("INFRA", ["GCP", "Cloud Run", "AWS", "Docker", "Kubernetes", "OpenObserve"]),
]
# ──────────────────────────────────────────────────────────────────

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
SERIF = "Georgia, 'Times New Roman', Times, serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
BG, PANEL, LINE, LINE2 = "#0f0e0c", "#161411", "#2c2822", "#3d372f"
TEXT, BODY, MUTED, RED = "#efe7da", "#c4bbad", "#948b7e", "#e8553f"


def svg(w, h, body, extra_style=""):
    style = f"<style>{extra_style}</style>" if extra_style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">{style}{body}</svg>\n')


def t(x, y, s, size=12, fam=MONO, fill=TEXT, weight="normal", anchor="start",
      ls=0, italic=False, extra=""):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{ls}"{st} {extra}>'
            f'{escape(s)}</text>')


def wrap(s, width_px, size, factor=0.52):
    maxc = int(width_px / (size * factor))
    lines, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > maxc and cur:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


def lines(x, y, ls, size, lh, **kw):
    return "".join(t(x, y + i * lh, l, size, **kw) for i, l in enumerate(ls))


def panel(w, h, r=8):
    return f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{r}" fill="{PANEL}" stroke="{LINE}"/>'


def write(name, data):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(data)


# ───────────────────────────── HERO ─────────────────────────────
def hero():
    W, H = 840, 376
    b = [f'<rect width="{W}" height="{H}" rx="10" fill="{BG}"/>', panel(W, H, 10)]
    for y in (22, 26):
        b.append(f'<line x1="24" y1="{y}" x2="816" y2="{y}" stroke="{LINE2}"/>')
    b += [t(24, 44, f"VOL. IV · @{LOGIN.upper()}", 9, fill=MUTED, ls=1.5),
          t(420, 44, "OPEN-SOURCE MONOGRAPH", 9.5, fill=TEXT, weight="bold", anchor="middle", ls=2),
          t(816, 44, "EDITION 2026", 9, fill=MUTED, anchor="end", ls=1.5),
          f'<line x1="24" y1="56" x2="816" y2="56" stroke="{LINE}"/>']
    # left column
    b += [f'<rect x="40" y="80" width="7" height="7" fill="{RED}"/>',
          t(54, 87, "GITHUB · AI · ML · FORWARD DEPLOYED ENGINEER", 9.5, fill=RED, weight="bold", ls=1.5),
          t(38, 140, NAME_1, 50, SERIF, TEXT, "bold"),
          t(38, 192, NAME_2, 50, SERIF, TEXT, "bold"),
          f'<rect class="blink" x="352" y="182" width="9" height="9" fill="{RED}"/>']
    b.append(lines(40, 228, ["AI & ML engineer building inference, retrieval",
                             "and data infrastructure that holds up under load."],
                   15.5, 22, fam=SERIF, fill=BODY, italic=True))
    b.append(t(40, 284, "AI ENGINEERING · ML ENGINEERING · FORWARD DEPLOYED ENGINEERING",
               9, fill=MUTED, ls=1.2))
    b.append(f'<line x1="40" y1="304" x2="528" y2="304" stroke="{LINE}"/>')
    b.append(t(40, 326, "COLOPHON · Python · C · FastAPI · DuckDB · Qdrant · Docker · GCP",
               9.5, fill=MUTED, ls=0.6))
    # FIG. 1 — causal self-attention map
    fx, fy, n, c = 404, 82, 8, 13
    rnd = random.Random(7)
    b.append(f'<rect x="{fx-8}" y="{fy-8}" width="{n*c+14}" height="{n*c+14}" fill="none" stroke="{LINE2}"/>')
    for i in range(n):
        for j in range(n):
            if j > i:
                col, op = LINE, 1
            else:
                col = RED
                op = round(0.18 + 0.82 * rnd.random() ** 1.6 if j != i else 0.95, 2)
            b.append(f'<rect class="att" style="animation-delay:{(i*n+j)*0.05:.2f}s" '
                     f'x="{fx+j*c}" y="{fy+i*c}" width="{c-2}" height="{c-2}" fill="{col}" opacity="{op}"/>')
    b.append(t(fx - 8, fy + n * c + 22, "FIG. 1 · CAUSAL", 8, fill=MUTED, ls=1))
    b.append(t(fx - 8, fy + n * c + 34, "SELF-ATTENTION", 8, fill=MUTED, ls=1))
    # right spec table
    b.append(f'<line x1="548" y1="74" x2="548" y2="334" stroke="{LINE}"/>')
    rows = [("AUTHOR", "Sanjay Gangadharam"), ("DISCIPLINE", "AI · ML · FDE"),
            ("PRIMARY STACK", "Python · C"), ("REPOSITORIES", STATS["repos"]),
            ("STARS EARNED", STATS["stars"]), ("DISPATCH", f"@{LOGIN}")]
    for i, (k, v) in enumerate(rows):
        y = 96 + i * 42
        b.append(t(568, y, k, 8.5, fill=MUTED, ls=1.4))
        fam, sz = (MONO, 10.5) if k == "DISPATCH" else (SERIF, 13.5)
        b.append(t(808, y + 1, v, sz, fam, TEXT, "bold", "end"))
        if i < len(rows) - 1:
            b.append(f'<line x1="568" y1="{y+18}" x2="808" y2="{y+18}" stroke="{LINE}"/>')
    for y in (350, 354):
        b.append(f'<line x1="24" y1="{y}" x2="816" y2="{y}" stroke="{LINE2}"/>')
    css = (".blink{animation:b 1.1s steps(1) infinite}@keyframes b{50%{opacity:0}}"
           ".att{animation:a 6s ease-in-out infinite}@keyframes a{0%,100%{filter:none}"
           "8%{filter:brightness(1.6)}}")
    write("hero.svg", svg(W, H, "".join(b), css))


# ───────────────────────────── PILLS ─────────────────────────────
def pill(name, label, filled=False):
    w = int(len(label) * 7.4 + 44)
    h = 36
    fill, stroke, tc, sq = (RED, RED, "#1a0f0c", "#1a0f0c") if filled else (PANEL, LINE2, TEXT, RED)
    body = (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="7" fill="{fill}" stroke="{stroke}"/>'
            f'<rect x="14" y="15" width="6" height="6" fill="{sq}"/>'
            + t(28, 22.5, label, 12, fill=tc, weight="bold"))
    write(name, svg(w, h, body))


def contact_pill(name, label, icon):
    w = int(len(label) * 7.4 + 54)
    h = 36
    if icon == "linkedin":
        mark = ('<rect x="12" y="9" width="18" height="18" rx="3" fill="#0a66c2"/>'
                + t(21, 22.5, "in", 11.5, SANS, "#ffffff", "bold", "middle"))
    else:  # mail envelope
        mark = (f'<rect x="12" y="11" width="18" height="14" rx="2" fill="none" stroke="{RED}" stroke-width="1.6"/>'
                f'<path d="M13 12.5 L21 19 L29 12.5" fill="none" stroke="{RED}" stroke-width="1.6"/>')
    body = (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="7" fill="{PANEL}" stroke="{LINE2}"/>'
            + mark + t(40, 22.5, label, 12, fill=TEXT, weight="bold"))
    write(name, svg(w, h, body))


# ───────────────────────────── SECTION HEADS ─────────────────────────────
def head(name, title, right):
    W, H = 840, 46
    b = [f'<rect x="0" y="6" width="{W}" height="3" fill="{LINE2}"/>',
         f'<line x1="0" y1="13" x2="{W}" y2="13" stroke="{LINE}"/>',
         t(0, 36, title, 15, SERIF, TEXT, "bold", ls=0.6),
         t(W, 35, right, 9, fill=MUTED, anchor="end", ls=1.4)]
    write(name, svg(W, H, "".join(b)))


# ───────────────────────────── REPO CARDS ─────────────────────────────
def card(i, r):
    W, H = 412, 214
    b = [panel(W, H),
         f'<path d="M8 0.5 H{W-8} A7.5 7.5 0 0 1 {W-0.5} 8 V3 H0.5 V8 A7.5 7.5 0 0 1 8 0.5Z" fill="{r["color"]}"/>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="3" fill="{r["color"]}"/>',
         t(22, 34, f'PLATE {r["plate"]} · {r["lang"].upper()}', 9, fill=r["color"], weight="bold", ls=1.4),
         t(W - 22, 34, f'★ {r["stars"]}', 10, fill=MUTED, anchor="end"),
         t(22, 70, r["name"], 21 if len(r["name"]) < 22 else 18, SERIF, TEXT, "bold")]
    b.append(lines(22, 100, wrap(r["desc"], W - 44, 12.5, 0.5)[:4], 12.5, 19, fam=SANS, fill=BODY))
    b.append(f'<line x1="22" y1="180" x2="{W-22}" y2="180" stroke="{LINE}"/>')
    lang = "Python" if "Caching" in r["lang"] else r["lang"]
    b.append(t(22, 199, f'{lang} · ★ {r["stars"]} · Forks {r["forks"]} · OSS', 9.5, fill=MUTED))
    b.append(t(W - 22, 199, "VIEW →", 9.5, fill=r["color"], weight="bold", anchor="end", ls=1))
    write(f"repo-{i+1}.svg", svg(W, H, "".join(b)))


# ───────────────────────────── FIELD NOTES ─────────────────────────────
def about():
    W, H = 840, 352
    b = [panel(W, H),
         f'<rect x="28" y="28" width="6" height="6" fill="{RED}"/>',
         t(42, 35, "§ 01 · THESIS", 9, fill=RED, weight="bold", ls=1.5)]
    q = ["Not merely AI-powered — computationally", "efficient, observable, scalable and", "fault-tolerant."]
    b.append(lines(28, 72, q, 22, 30, fam=SERIF, fill=TEXT, italic=True))
    p = ("Infrastructure-first. Beyond making an application work, I want to know how it behaves "
         "under growing workloads, memory pressure, concurrent requests and network failures — and "
         "to build systems that process millions of records with minimal manual intervention.")
    b.append(lines(28, 182, wrap(p, 470, 13, 0.5), 13, 20, fam=SANS, fill=BODY))
    b.append(f'<line x1="28" y1="284" x2="498" y2="284" stroke="{LINE}"/>')
    b.append(t(28, 306, "NOW SHARPENING", 8.5, fill=MUTED, ls=1.4))
    b.append(t(28, 326, "Python · testing · debugging · DSA · design patterns · system design",
               10.5, fill=TEXT))
    # figure 2: RAG practice
    b.append(f'<line x1="526" y1="28" x2="526" y2="324" stroke="{LINE}"/>')
    b.append(t(548, 35, "FIG. 2 · RAG ARCHITECTURE", 9, fill=MUTED, ls=1.4))
    rag = ("Hands-on experience designing end-to-end RAG architectures with a focus on retrieval "
           "accuracy, contextual relevance, inference latency, semantic caching and reducing "
           "hallucinations, while exploring the engineering trade-offs between retrieval quality, "
           "computational efficiency and production scalability.")
    b.append(lines(548, 60, wrap(rag, 262, 12, 0.5), 12, 18, fam=SANS, fill=BODY))
    b.append(t(548, 218, "BUILDING TOWARD", 8.5, fill=MUTED, ls=1.4))
    roles = [("AI Engineer", "RAG, agents, LLM serving & evaluation"),
             ("ML Engineer", "features, models & production ML pipelines"),
             ("Forward Deployed Engineer", "shipping AI into real customer systems")]
    for k, (r, sub) in enumerate(roles):
        y = 242 + k * 32
        b.append(t(548, y, f"0{k+1}", 9.5, fill=RED, weight="bold"))
        b.append(t(574, y, r, 14, SERIF, TEXT, "bold"))
        b.append(t(574, y + 15, sub, 10.5, SANS, MUTED))
    write("about.svg", svg(W, H, "".join(b)))


# ───────────────────────────── ARCHITECTURE ─────────────────────────────
def box(x, y, w, h, title, sub, col=TEXT, accent=LINE2):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{BG}" stroke="{accent}"/>'
            + t(x + 14, y + 24, title, 9.5, fill=col, weight="bold", ls=1.4)
            + t(x + 14, y + 43, sub, 11, SANS, BODY))


def arrow(x1, y1, x2, y2):
    return (f'<line class="flow" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{RED}" '
            f'stroke-width="1.5" stroke-dasharray="4 4"/>'
            f'<circle cx="{x2}" cy="{y2}" r="2.5" fill="{RED}"/>')


def arch():
    """Architecture drawn only from the repositories themselves."""
    W, H = 840, 290
    b = [panel(W, H),
         t(28, 34, "PLATE V · INSIDE THE REPOSITORIES", 9, fill=RED, weight="bold", ls=1.5),
         t(812, 34, "HOW TWO OF THE PLATES ARE BUILT", 9, fill=MUTED, anchor="end", ls=1.4)]
    # CacheForge request path
    b.append(t(28, 66, "PLATE II · CACHEFORGE — REQUEST PATH", 9, fill="#6ea8fe", weight="bold", ls=1.3))
    b.append(t(812, 66, "CONTAINERIZED · DOCKER", 8.5, fill=MUTED, anchor="end", ls=1.3))
    b.append(f'<rect x="196" y="76" width="624" height="76" rx="8" fill="none" stroke="#6ea8fe" '
             f'stroke-opacity="0.45" stroke-dasharray="5 4"/>')
    cf = [(28, 150, "CLIENT", "HTTP requests"), (206, 170, "HTTP API", "GET · SET · DELETE"),
          (404, 190, "CACHE ENGINE", "locks · thread-safe ops"),
          (622, 188, "STORE", "LRU eviction · TTL")]
    for x, w, ti, su in cf:
        b.append(box(x, 86, w, 56, ti, su, accent="#6ea8fe" if ti == "CACHE ENGINE" else LINE2))
    for (x, w, *_), (nx, *_) in zip(cf, cf[1:]):
        b.append(arrow(x + w, 114, nx - 2, 114))
    # predictive-maintenance pipeline
    b.append(t(28, 190, "PLATE I · PREDICTIVE-MAINTENANCE — ML PIPELINE", 9, fill=RED, weight="bold", ls=1.3))
    pm = [("SENSOR DATA", "temp · torque · wear"), ("PREPROCESS", "nulls · scaling"),
          ("FEATURES", "engineered signals"), ("CLASSIFIER", "imbalance-aware"),
          ("EVALUATION", "cross-validation")]
    bw, gap = 140, 21
    for k, (ti, su) in enumerate(pm):
        x = 28 + k * (bw + gap)
        b.append(box(x, 202, bw, 56, ti, su, accent=RED if ti == "CLASSIFIER" else LINE2))
        if k:
            b.append(arrow(x - gap, 230, x - 2, 230))
    css = ".flow{animation:f 1s linear infinite}@keyframes f{to{stroke-dashoffset:-8}}"
    write("architecture.svg", svg(W, H, "".join(b), css))


# ───────────────────────────── STACK ─────────────────────────────
def stack():
    W = 840
    b, y = [], 30
    b.append(t(28, y + 4, "PLATE VI · INSTRUMENTS", 9, fill=RED, weight="bold", ls=1.5))
    y += 26
    for cat, items in STACK:
        x = 180
        row_y = y
        b.append(t(28, row_y + 17, cat, 9, fill=MUTED, ls=1.4))
        for it in items:
            w = int(len(it) * 6.9 + 22)
            if x + w > W - 28:
                x = 180; y += 34
            b.append(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="5" fill="{BG}" stroke="{LINE2}"/>')
            b.append(t(x + w / 2, y + 17, it, 11, fill=TEXT, anchor="middle"))
            x += w + 8
        y += 34
        b.append(f'<line x1="28" y1="{y-4}" x2="{W-28}" y2="{y-4}" stroke="{LINE}"/>')
    H = y + 14
    write("stack.svg", svg(W, H, panel(W, H) + "".join(b)))


# ───────────────────────────── TRAJECTORY ─────────────────────────────
def trajectory():
    W, H = 840, 196
    stages = [("APPLICATION DEVELOPER", "Python · APIs · ML pipelines", "NOW"),
              ("BACKEND & DATA SYSTEMS", "caches · query engines · SQL", ""),
              ("AI INFRA & INFERENCE", "gateways · serving · KV cache", ""),
              ("SYSTEMS ARCHITECT", "autonomous data flywheels", "GOAL")]
    b = [panel(W, H), t(28, 34, "PLATE VII · TRAJECTORY", 9, fill=RED, weight="bold", ls=1.5)]
    x0, x1, ly = 60, 780, 88
    b.append(f'<line x1="{x0}" y1="{ly}" x2="{x1}" y2="{ly}" stroke="{LINE2}" stroke-width="2"/>')
    b.append(f'<line x1="{x0}" y1="{ly}" x2="{x0+70}" y2="{ly}" stroke="{RED}" stroke-width="2"/>')
    for k, (a, s, tag) in enumerate(stages):
        x = x0 + k * (x1 - x0) / 3
        if k == 0:
            b.append(f'<circle class="pulse" cx="{x}" cy="{ly}" r="14" fill="none" stroke="{RED}"/>')
        b.append(f'<circle cx="{x}" cy="{ly}" r="6" fill="{RED if k == 0 else BG}" stroke="{RED if k in (0, 3) else LINE2}" stroke-width="2"/>')
        anchor = "start" if k == 0 else "end" if k == 3 else "middle"
        tx = x - 6 if k == 0 else x + 6 if k == 3 else x
        b.append(t(tx, 128, f"0{k+1}", 10, fill=RED, weight="bold", anchor=anchor))
        b.append(t(tx, 148, a, 9.5, fill=TEXT, weight="bold", anchor=anchor, ls=1))
        b.append(t(tx, 168, s, 11.5, SERIF, BODY, anchor=anchor, italic=True))
        if tag:
            b.append(t(x, ly - 18, tag, 8.5, fill=MUTED, anchor="middle", ls=1.5))
    css = (".pulse{transform-box:fill-box;transform-origin:center;animation:p 2s ease-out infinite}"
           "@keyframes p{0%{transform:scale(.4);opacity:1}100%{transform:scale(1.4);opacity:0}}")
    write("trajectory.svg", svg(W, H, "".join(b), css))


# ───────────────────────────── ACTIVITY (space shooter) ─────────────────────────────
def contributions():
    tok = os.environ.get("GITHUB_TOKEN")
    if not tok:
        return None
    q = ('query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{'
         'totalContributions weeks{contributionDays{contributionCount weekday}}}}}}')
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": q, "variables": {"l": LOGIN}}).encode(),
                                 headers={"Authorization": f"bearer {tok}", "User-Agent": "readme-builder"})
    try:
        cal = json.load(urllib.request.urlopen(req, timeout=20))["data"]["user"][
            "contributionsCollection"]["contributionCalendar"]
    except Exception as e:  # fall back to demo grid
        print("GraphQL failed:", e, file=sys.stderr)
        return None
    weeks = cal["weeks"][-53:]
    grid = [[0] * 7 for _ in weeks]
    for wi, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            grid[wi][d["weekday"]] = d["contributionCount"]
    return grid, cal["totalContributions"]


def activity():
    W, H = 840, 262
    data = contributions()
    live = data is not None
    if live:
        counts, total = data
    else:
        rnd = random.Random(42)
        counts = [[(rnd.choice([0, 0, 0, 0, 1, 1, 2, 3, 5, 8]) if rnd.random() < .45 else 0)
                   for _ in range(7)] for _ in range(53)]
        total = sum(map(sum, counts))
    mx = max(1, max(map(max, counts)))
    shades = ["#1d1a16", "#3a342c", "#6b6155", "#a89c8a", TEXT]

    def lvl(v):
        return 0 if v == 0 else min(4, 1 + int(3 * v / mx + 0.0001)) if mx > 1 else 2

    gx, gy, c = 84, 62, 13
    T = 14.0  # seconds per sweep
    sx0, sx1 = gx - 10, gx + 53 * c
    b = [panel(W, H),
         f'<rect x="28" y="26" width="6" height="6" fill="{RED}"/>',
         t(42, 33, "SPACE SHOOTER", 9, fill=RED, weight="bold", ls=1.5),
         t(812, 33, f"@{LOGIN} · {'LIVE SVG' if live else 'DEMO GRID'}", 9, fill=MUTED, anchor="end", ls=1.2)]
    for lab, row in (("MON", 1), ("WED", 3), ("FRI", 5)):
        b.append(t(40, gy + row * c + 9, lab, 8, fill=MUTED, ls=1))
    targets = 0
    for wi, col in enumerate(counts):
        cx = gx + wi * c
        for d, v in enumerate(col):
            L = lvl(v)
            cy = gy + d * c
            if L == 0:
                b.append(f'<rect x="{cx}" y="{cy}" width="{c-3}" height="{c-3}" rx="2" fill="{shades[0]}"/>')
                continue
            targets += 1
            delay = T * 0.9 * (cx + 5 - sx0) / (sx1 - sx0) + d * 0.04
            b.append(f'<rect class="cell" style="animation-delay:{delay:.2f}s" x="{cx}" y="{cy}" '
                     f'width="{c-3}" height="{c-3}" rx="2" fill="{shades[L]}"/>')
            travel = (196 - cy) / 196 * 0.035 * T
            b.append(f'<rect class="shot" style="--d:{196 - cy}px;animation-delay:{delay - travel:.2f}s" x="{cx+4}" '
                     f'y="{cy}" width="2" height="8" fill="{RED}"/>')
    # ship
    ship = (f'<g class="ship"><path d="M0 -14 L11 8 L0 3 L-11 8 Z" fill="{BG}" stroke="{TEXT}" stroke-width="1.5"/>'
            f'<path d="M0 -6 L4 4 L0 2 L-4 4 Z" fill="{RED}"/></g>')
    b.append(f'<g transform="translate({sx0} 200)">{ship}</g>')
    b.append(f'<line x1="28" y1="222" x2="812" y2="222" stroke="{LINE}"/>')
    b.append(f'<rect x="28" y="236" width="6" height="6" fill="{RED}"/>')
    src = "GITHUB GRAPHQL · REBUILT DAILY" if live else "SEEDED DEMO · SET GITHUB_TOKEN FOR LIVE"
    b.append(t(42, 243, f"{src} · {targets} TARGETS · {total} CONTRIBUTIONS", 8.5, fill=MUTED, ls=1.1))
    lx = 812 - 5 * 13 - 34
    b.append(t(lx - 6, 243, "LESS", 8, fill=MUTED, anchor="end"))
    for k, s in enumerate(shades):
        b.append(f'<rect x="{lx + k*13}" y="234" width="10" height="10" rx="2" fill="{s}"/>')
    b.append(t(lx + 5 * 13 + 2, 243, "MORE", 8, fill=MUTED))
    dist = sx1 - sx0
    css = (f".ship{{animation:mv {T}s linear infinite}}"
           f"@keyframes mv{{0%{{transform:translateX(0)}}90%{{transform:translateX({dist}px)}}"
           f"100%{{transform:translateX(0)}}}}"
           f".shot{{opacity:0;transform-box:view-box;animation:sh {T}s linear infinite}}"
           f"@keyframes sh{{0%{{opacity:1;transform:translateY(var(--d,0))}}"
           f"3.5%{{opacity:1;transform:translateY(0)}}3.6%,100%{{opacity:0}}}}"
           f".cell{{animation:hit {T}s linear infinite}}"
           f"@keyframes hit{{0%{{fill:#fff}}2%{{fill:{RED}}}5%,94%{{fill:#26221d}}100%{{}}}}")
    out = "".join(b)
    write("activity.svg", svg(W, H, out, css))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    hero()
    pill("pill-handle.svg", f"@{LOGIN}", True)
    contact_pill("pill-linkedin.svg", f"in/{LINKEDIN}", "linkedin")
    contact_pill("pill-email.svg", "Email me", "mail")
    pill("pill-featured.svg", "CacheForge · in-memory cache")
    pill("pill-repos.svg", f'{STATS["repos"].split()[0]} Repositories')
    head("head-notes.svg", "FIELD NOTES", "§ 01 · WHO IS BUILDING THIS")
    head("head-repos.svg", "SELECTED REPOSITORIES", "04 VERIFIED REPOS")
    head("head-arch.svg", "SYSTEMS & INSTRUMENTS", "WHAT I BUILD · WHAT I BUILD IT WITH")
    head("head-activity.svg", "CONTRIBUTION ACTIVITY", f"@{LOGIN}")
    for i, r in enumerate(REPOS):
        card(i, r)
    about(); arch(); stack(); trajectory(); activity()
    print("wrote", sorted(os.listdir(OUT)))
