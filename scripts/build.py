#!/usr/bin/env python3
"""Builds every SVG plate used by the profile README.

Run:  python scripts/build.py
With GITHUB_TOKEN set, assets/activity.svg is drawn from your real
contribution calendar (GitHub GraphQL); without it, a seeded demo grid.
Edit the CONFIG block below to change text, stats and repositories.
"""
import json, math, os, random, sys, urllib.parse, urllib.request
from xml.sax.saxutils import escape

# ───────────────────────────── CONFIG ─────────────────────────────
LOGIN = "sanjayofficialworks-ai"
LINKEDIN = "sanjay-gangadharam-s"
EMAIL = "sanjayofficialworks@gmail.com"
NAME_1, NAME_2 = "Sanjay", "Gangadharam"
# ── Project cards: picked automatically ──
# The workflow reads your public repos and shows the 4 most recently pushed,
# skipping forks, this profile repo, archived repos and the filters below.
CARD_COUNT = 4
SKIP_REPOS = {LOGIN}                      # never show these by name
SKIP_TOPICS = {"blockchain", "ethereum", "solidity", "web3", "smart-contracts"}
SKIP_LANGUAGES = {"Solidity"}
FRONTEND_LANGUAGES = {"HTML", "CSS", "JavaScript", "TypeScript", "Vue", "Svelte", "SCSS"}
# A frontend-language repo is still shown if it has one of these topics.
BACKEND_TOPICS = {"python", "backend", "api", "rest-api", "flask", "fastapi",
                  "machine-learning", "ml", "ai", "data", "mlops"}
# Optional per-repo tweaks (shorter title, better wording, language label).
OVERRIDES = {
    "CacheForge": dict(lang="Python",
        desc="A Redis-inspired in-memory cache built from scratch: TTL expiration, LRU "
             "eviction, thread-safe operations, a Flask REST API and Docker deployment."),
    "predictive-maintance": dict(
        desc="Predicts machine failure from live sensor readings (temperature, speed, "
             "torque, tool wear) so factories can fix equipment before it breaks."),
    "Energy-Load-Forecasting-Using-Machine-Learning": dict(title="Energy-Load-Forecasting",
        desc="Forecasts hourly electricity demand for the PJM East region with XGBoost, "
             "using calendar features (hour, day, month) and evaluated by RMSE."),
    "hpp": dict(desc="End-to-end ML pipeline that predicts house sale prices on the Ames "
                     "Housing dataset, orchestrated with ZenML and tracked in MLflow."),
    "sentiment-analysis": dict(lang="Python",
        desc="Scores recent stock-news headlines with FinBERT, served through a FastAPI "
             "service that adds live market data and a short impact summary."),
}
# Used only when GitHub can't be reached (e.g. running the script locally).
FALLBACK = dict(total=10, stars=4, repos=[
    dict(name="CacheForge", language="JavaScript", stars=1, forks=0, branch="main"),
    dict(name="predictive-maintance", language="Jupyter Notebook", stars=3, forks=1, branch="main"),
    dict(name="Energy-Load-Forecasting-Using-Machine-Learning", language="Python", stars=0, forks=0, branch="main"),
    dict(name="hpp", language="Python", stars=0, forks=0, branch="main"),
])
# ── Architecture diagram for the newest project ──
# Shown only when the newest card's repo has a spec: either ARCH_PATH inside that
# repo, or architectures/<repo-name>.json here in the profile repo.
ARCH_PATH = "profile/architecture.json"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CARD_COLORS = ["#6ea8fe", "#e8553f", "#4fbf8f", "#e0a84a"]
# ── Instruments (tech stack): detected automatically ──
# The workflow scans the Python code, notebooks and infra files of every repo
# that passes the card filters, and keeps only the names in KNOWN_IMPORTS /
# infra checks below. Frontend and other languages are never listed.
STACK_ORDER = ["LANGUAGES", "BACKEND", "DATA & ML", "AI & NLP", "MLOPS", "CLOUD & INFRA"]
PINNED = {  # always shown, even if no repo uses them yet
    "LANGUAGES": ["SQL"],
    "CLOUD & INFRA": ["AWS", "GCP", "Docker", "Kubernetes"],
}
KNOWN_IMPORTS = {  # top-level Python import -> (row, label)
    "fastapi": ("BACKEND", "FastAPI"), "flask": ("BACKEND", "Flask"), "django": ("BACKEND", "Django"),
    "pydantic": ("BACKEND", "Pydantic"), "sqlalchemy": ("BACKEND", "SQLAlchemy"),
    "pytest": ("BACKEND", "pytest"), "celery": ("BACKEND", "Celery"), "redis": ("BACKEND", "Redis"),
    "psycopg2": ("BACKEND", "PostgreSQL"), "pymysql": ("BACKEND", "MySQL"), "sqlite3": ("LANGUAGES", "SQL"),
    "pandas": ("DATA & ML", "Pandas"), "numpy": ("DATA & ML", "NumPy"), "polars": ("DATA & ML", "Polars"),
    "duckdb": ("DATA & ML", "DuckDB"), "pyarrow": ("DATA & ML", "PyArrow"), "scipy": ("DATA & ML", "SciPy"),
    "sklearn": ("DATA & ML", "scikit-learn"), "xgboost": ("DATA & ML", "XGBoost"),
    "lightgbm": ("DATA & ML", "LightGBM"), "imblearn": ("DATA & ML", "imbalanced-learn"),
    "statsmodels": ("DATA & ML", "statsmodels"), "matplotlib": ("DATA & ML", "Matplotlib"),
    "seaborn": ("DATA & ML", "Seaborn"), "plotly": ("DATA & ML", "Plotly"),
    "transformers": ("AI & NLP", "Hugging Face Transformers"), "torch": ("AI & NLP", "PyTorch"),
    "tensorflow": ("AI & NLP", "TensorFlow"), "langchain": ("AI & NLP", "LangChain"),
    "sentence_transformers": ("AI & NLP", "Sentence Transformers"), "openai": ("AI & NLP", "OpenAI API"),
    "nltk": ("AI & NLP", "NLTK"), "spacy": ("AI & NLP", "spaCy"), "qdrant_client": ("AI & NLP", "Qdrant"),
    "zenml": ("MLOPS", "ZenML"), "mlflow": ("MLOPS", "MLflow"),
    "boto3": ("CLOUD & INFRA", "AWS"), "google.cloud": ("CLOUD & INFRA", "GCP"),
}
FALLBACK_STACK = {  # used only when GitHub can't be reached
    "LANGUAGES": ["Python", "SQL"],
    "BACKEND": ["FastAPI", "Flask", "Pydantic", "pytest"],
    "DATA & ML": ["Pandas", "NumPy", "scikit-learn", "XGBoost", "imbalanced-learn", "Matplotlib", "Seaborn", "Jupyter"],
    "AI & NLP": ["Hugging Face Transformers"],
    "MLOPS": ["ZenML", "MLflow"],
    "CLOUD & INFRA": ["AWS", "GCP", "Docker", "Kubernetes"],
}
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


STATS = {"repos": "", "stars": ""}  # filled in from GitHub at build time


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
    basic = {"Matplotlib", "Seaborn", "Jupyter", "NumPy", "Pandas", "Pydantic"}  # too generic to headline
    colo = ["Python"] + [next((i for i in items if i not in basic), items[0])
                         for row, items in STACK if row != "LANGUAGES" and items][:5]
    b.append(t(40, 326, "COLOPHON · " + " · ".join(colo),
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
            ("PRIMARY STACK", "Python"), ("REPOSITORIES", STATS["repos"]),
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


# ───────────────────────────── PROJECTS (from GitHub) ─────────────────────────────
ROMAN = ["I", "II", "III", "IV", "V", "VI"]
SCAN = []  # every repo that passes the filters (for the stack scan)
STACK = []  # filled in at build time


def gh_json(url, token=None):
    headers = {"User-Agent": "readme-builder", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return json.load(r)


def fetch_repos():
    """All public repos owned by LOGIN, or None if GitHub can't be reached."""
    tok = os.environ.get("GITHUB_TOKEN")
    if not tok:
        return None
    try:
        data = gh_json(f"https://api.github.com/users/{LOGIN}/repos?per_page=100&type=owner&sort=pushed", tok)
    except Exception as e:
        print("repo list failed:", e, file=sys.stderr)
        return None
    return [dict(name=r["name"], language=r.get("language") or "", stars=r["stargazers_count"],
                 forks=r["forks_count"], fork=r["fork"], archived=r.get("archived", False),
                 topics=set(r.get("topics") or []), desc=r.get("description") or "",
                 pushed=r.get("pushed_at") or "", branch=r.get("default_branch") or "main")
            for r in data]


def wanted(r):
    if r.get("fork") or r.get("archived") or r["name"] in SKIP_REPOS:
        return False
    topics = r.get("topics", set())
    if topics & SKIP_TOPICS or r["language"] in SKIP_LANGUAGES:
        return False
    if r["language"] in FRONTEND_LANGUAGES and not (topics & BACKEND_TOPICS) and r["name"] not in OVERRIDES:
        return False
    return True


def pick_projects():
    repos = fetch_repos()
    live = repos is not None
    if live:
        STATS["repos"] = f"{len(repos)} Public"
        STATS["stars"] = f"{sum(r['stars'] for r in repos if not r['fork'])} Total"
        eligible = sorted(filter(wanted, repos), key=lambda r: r["pushed"], reverse=True)
        chosen = eligible[:CARD_COUNT]
        SCAN.extend(eligible)
    else:
        STATS["repos"] = f"{FALLBACK['total']} Public"
        STATS["stars"] = f"{FALLBACK['stars']} Total"
        chosen = FALLBACK["repos"]
    out = []
    for i, r in enumerate(chosen):
        o = OVERRIDES.get(r["name"], {})
        title = o.get("title", r["name"])
        if len(title) > 30:
            title = title[:29] + "…"
        lang = o.get("lang", r["language"] or "Code")
        out.append(dict(plate=ROMAN[i], color=CARD_COLORS[i % len(CARD_COLORS)], url=r["name"],
                        name=title, lang=lang, stars=r["stars"], forks=r["forks"],
                        desc=o.get("desc", r.get("desc") or "No description yet."),
                        branch=r.get("branch", "main")))
    return out, live


import re as _re
_IMPORT = _re.compile(r"^\s*(?:from|import)\s+([A-Za-z_][\w.]*)", _re.M)


def _imports(text):
    out = set()
    for m in _IMPORT.findall(text):
        out.add("google.cloud" if m.startswith("google.cloud") else m.split(".")[0])
    return out


def scan_files(files):
    """files: list of (path, text-or-None). Returns {row: set(labels)}."""
    found = {}

    def add(row, label):
        found.setdefault(row, set()).add(label)
    for path, text in files:
        low = path.lower()
        name = low.rsplit("/", 1)[-1]
        if low.endswith(".py"):
            add("LANGUAGES", "Python")
        if low.endswith(".ipynb"):
            add("LANGUAGES", "Python"); add("DATA & ML", "Jupyter")
            try:
                text = "\n".join("".join(c.get("source", "")) for c in json.loads(text or "{}").get("cells", [])
                                 if c.get("cell_type") == "code")
            except Exception:
                text = ""
        if low.endswith(".sql"):
            add("LANGUAGES", "SQL")
        if name == "dockerfile" or name.startswith("dockerfile."):
            add("CLOUD & INFRA", "Docker")
        if name in ("docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"):
            add("CLOUD & INFRA", "Docker")
        if low.endswith((".yml", ".yaml")) and text and _re.search(r"^kind:\s*(Deployment|Service|StatefulSet)", text, _re.M):
            add("CLOUD & INFRA", "Kubernetes")
        if name in ("cloudbuild.yaml", "app.yaml") or "/.gcloud" in low:
            add("CLOUD & INFRA", "GCP")
        if low.endswith((".py", ".ipynb")) and text:
            for mod in _imports(text):
                if mod in KNOWN_IMPORTS:
                    add(*KNOWN_IMPORTS[mod])
    return found


def _raw(repo, branch, path):
    url = f"https://raw.githubusercontent.com/{LOGIN}/{repo}/{branch}/{urllib.parse.quote(path)}"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "readme-builder"}),
                                timeout=20) as r:
        return r.read(400_000).decode("utf-8", "replace")


def detect_stack(repos):
    """Merge what every repo actually uses, plus PINNED. None if nothing could be read."""
    local = os.environ.get("STACK_DIRS")  # for local testing: colon-separated clone paths
    tok = os.environ.get("GITHUB_TOKEN")
    merged, scanned, uses = {}, 0, {}
    if local:
        jobs = []
        for d in local.split(":"):
            files = []
            for root, dirs, fs in os.walk(d):
                dirs[:] = [x for x in dirs if x not in (".git", "node_modules", ".venv", "venv")]
                for f in fs:
                    pth = os.path.join(root, f)
                    rel = os.path.relpath(pth, d)
                    txt = None
                    if rel.lower().endswith((".py", ".ipynb", ".yml", ".yaml")):
                        txt = open(pth, encoding="utf-8", errors="replace").read()
                    files.append((rel, txt))
            jobs.append(files)
    elif tok and repos:
        jobs = []
        for r in repos:
            try:
                tree = gh_json(f"https://api.github.com/repos/{LOGIN}/{r['name']}/git/trees/"
                               f"{r['branch']}?recursive=1", tok).get("tree", [])
            except Exception as e:
                print("tree failed:", r["name"], e, file=sys.stderr)
                continue
            files, fetched = [], 0
            for node in tree:
                pth = node.get("path", "")
                if node.get("type") != "blob" or any(x in pth for x in ("node_modules/", ".venv/", "venv/")):
                    continue
                txt = None
                if pth.lower().endswith((".py", ".ipynb", ".yml", ".yaml")) and fetched < 80 \
                        and node.get("size", 0) < 2_000_000:
                    try:
                        txt = _raw(r["name"], r["branch"], pth); fetched += 1
                    except Exception:
                        txt = None
                files.append((pth, txt))
            jobs.append(files)
    else:
        return None
    for files in jobs:
        scanned += 1
        for row, labels in scan_files(files).items():
            merged.setdefault(row, set()).update(labels)
            for lb in labels:
                uses[lb] = uses.get(lb, 0) + 1  # how many repos use it
    if not scanned:
        return None
    for row, labels in PINNED.items():
        merged.setdefault(row, set()).update(labels)
    first = {"LANGUAGES": ["Python", "SQL"]}
    out = []
    for row in STACK_ORDER:
        items = merged.get(row)
        if not items:
            continue
        lead = [x for x in first.get(row, []) if x in items]
        rest = sorted(items - set(lead), key=lambda x: (-uses.get(x, 0), x.lower()))
        out.append((row, lead + rest))
    return out


def card(i, r):
    W, H = 412, 214
    desc = wrap(r["desc"], W - 44, 12.5, 0.5)
    if len(desc) > 4:
        desc = desc[:4]
        desc[3] = desc[3].rstrip(".,;: ") + "…"
    b = [panel(W, H),
         f'<path d="M8 0.5 H{W-8} A7.5 7.5 0 0 1 {W-0.5} 8 V3 H0.5 V8 A7.5 7.5 0 0 1 8 0.5Z" fill="{r["color"]}"/>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="3" fill="{r["color"]}"/>',
         t(22, 34, f'PLATE {r["plate"]} · {r["lang"].upper()}', 9, fill=r["color"], weight="bold", ls=1.4),
         t(W - 22, 34, f'★ {r["stars"]}', 10, fill=MUTED, anchor="end"),
         t(22, 70, r["name"], 21 if len(r["name"]) < 22 else 18, SERIF, TEXT, "bold"),
         lines(22, 100, desc, 12.5, 19, fam=SANS, fill=BODY),
         f'<line x1="22" y1="180" x2="{W-22}" y2="180" stroke="{LINE}"/>',
         t(22, 199, f'{r["lang"]} · ★ {r["stars"]} · Forks {r["forks"]} · OSS', 9.5, fill=MUTED),
         t(W - 22, 199, "VIEW →", 9.5, fill=r["color"], weight="bold", anchor="end", ls=1)]
    write(f"repo-{i+1}.svg", svg(W, H, "".join(b)))


# ───────────────────────────── ARCHITECTURE (newest project only) ─────────────────────────────
def load_architecture(project):
    """Reads ARCH_PATH from the newest project's repo; None when it has none."""
    local = os.environ.get("ARCH_FILE") or os.path.join(ROOT, "architectures", f"{project['url']}.json")
    spec = None
    try:  # 1) the project's own repo
        url = (f"https://raw.githubusercontent.com/{LOGIN}/{project['url']}/"
               f"{project['branch']}/{ARCH_PATH}")
        if not os.environ.get("ARCH_FILE"):
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "readme-builder"}),
                                        timeout=20) as r:
                spec = json.load(r)
    except Exception:
        spec = None
    if spec is None and os.path.exists(local):  # 2) this profile repo
        try:
            with open(local, encoding="utf-8") as f:
                spec = json.load(f)
        except Exception:
            spec = None
    if not isinstance(spec, dict):
        return None
    steps = [st for st in spec.get("steps", []) if isinstance(st, dict) and st.get("name")][:6]
    return dict(spec, steps=steps) if len(steps) >= 2 else None


def architecture(project, spec):
    W, H = 840, 200
    col = project["color"]
    steps = spec["steps"]
    n, gap = len(steps), 22
    bw = (W - 56 - gap * (n - 1)) / n
    title = str(spec.get("title", "Architecture"))[:48]
    b = [panel(W, H),
         t(28, 34, f'PLATE {project["plate"]} · {project["name"].upper()} — {title.upper()}', 9,
           fill=col, weight="bold", ls=1.4),
         t(812, 34, "NEWEST PROJECT · FROM ITS REPO", 9, fill=MUTED, anchor="end", ls=1.4)]
    xs = [28 + k * (bw + gap) for k in range(n)]
    grp = spec.get("group")
    if isinstance(grp, dict):
        try:
            g0, g1 = max(0, int(grp.get("from", 0))), min(n - 1, int(grp.get("to", n - 1)))
            if g0 <= g1:
                b.append(f'<rect x="{xs[g0]-10:.1f}" y="70" width="{xs[g1]+bw-xs[g0]+20:.1f}" height="100" '
                         f'rx="8" fill="none" stroke="{col}" stroke-opacity="0.45" stroke-dasharray="5 4"/>')
                b.append(t(xs[g1] + bw + 6, 186, str(grp.get("label", ""))[:40].upper(), 8.5,
                           fill=MUTED, anchor="end", ls=1.3))
        except (TypeError, ValueError):
            pass
    maxc = int((bw - 24) / 6.1)
    for k, st in enumerate(steps):
        x = xs[k]
        name = str(st["name"])[:maxc].upper()
        detail = str(st.get("detail", ""))
        detail = detail if len(detail) <= maxc + 4 else detail[:maxc + 3] + "…"
        accent = col if st.get("highlight") else LINE2
        b.append(f'<rect x="{x:.1f}" y="88" width="{bw:.1f}" height="64" rx="6" fill="{BG}" stroke="{accent}"/>')
        b.append(t(round(x + 14, 1), 114, name, 9.5, fill=TEXT, weight="bold", ls=1.3))
        b.append(t(round(x + 14, 1), 134, detail, 11, SANS, BODY))
        if k:
            x1, x2 = xs[k - 1] + bw, x - 2
            b.append(f'<line class="flow" x1="{x1:.1f}" y1="120" x2="{x2:.1f}" y2="120" stroke="{col}" '
                     f'stroke-width="1.5" stroke-dasharray="4 4"/><circle cx="{x2:.1f}" cy="120" r="2.5" fill="{col}"/>')
    css = ".flow{animation:f 1s linear infinite}@keyframes f{to{stroke-dashoffset:-8}}"
    write("architecture.svg", svg(W, H, "".join(b), css))


# ───────────────────────────── OPEN-SOURCE CONTRIBUTIONS ─────────────────────────────
def fetch_oss():
    """Pull requests LOGIN opened in repositories owned by someone else."""
    if os.environ.get("OSS_FILE"):  # for trying the plate out locally
        with open(os.environ["OSS_FILE"], encoding="utf-8") as f:
            return json.load(f)
    tok = os.environ.get("GITHUB_TOKEN")
    if not tok:
        return None
    q = f"type:pr+author:{LOGIN}+-user:{LOGIN}"
    try:
        res = gh_json(f"https://api.github.com/search/issues?q={q}&sort=created&order=desc&per_page=100", tok)
    except Exception as e:
        print("PR search failed:", e, file=sys.stderr)
        return None
    prs = []
    for it in res.get("items", []):
        repo = it["repository_url"].split("/repos/")[-1]
        merged = bool((it.get("pull_request") or {}).get("merged_at"))
        state = "merged" if merged else it["state"]
        prs.append(dict(repo=repo, title=it["title"], state=state,
                        date=it["created_at"][:10], url=it["html_url"]))
    return dict(total=res.get("total_count", len(prs)), prs=prs)


def oss(data):
    import datetime as dt
    prs = data["prs"]
    merged = sum(p["state"] == "merged" for p in prs)
    repos = len({p["repo"] for p in prs})
    last = prs[0]["date"] if prs else ""
    rows = prs[:4]
    W, H = 840, 150 + 34 * len(rows)
    b = [panel(W, H),
         f'<rect x="28" y="28" width="6" height="6" fill="{RED}"/>',
         t(42, 35, "UPSTREAM WORK", 9, fill=RED, weight="bold", ls=1.5),
         t(812, 35, "PULL REQUESTS TO PROJECTS I DON'T OWN", 9, fill=MUTED, anchor="end", ls=1.4)]
    since = ""
    if last:
        days = (dt.date.today() - dt.date.fromisoformat(last)).days
        since = "today" if days == 0 else f"{days}d ago"
    tiles = [("PULL REQUESTS", str(data["total"])), ("MERGED", str(merged)),
             ("PROJECTS", str(repos)), ("LATEST", since or "—")]
    tw = (W - 56 - 3 * 14) / 4
    for k, (lab, val) in enumerate(tiles):
        x = 28 + k * (tw + 14)
        b.append(f'<rect x="{x:.1f}" y="52" width="{tw:.1f}" height="62" rx="6" fill="{BG}" stroke="{LINE2}"/>')
        b.append(t(round(x + 14, 1), 72, lab, 8.5, fill=MUTED, ls=1.3))
        b.append(t(round(x + 14, 1), 102, val, 24, SERIF, TEXT, "bold"))
    colors = {"merged": "#b392f0", "open": "#4fbf8f", "closed": MUTED}
    for k, pr in enumerate(rows):
        y = 140 + k * 34
        c = colors.get(pr["state"], MUTED)
        b.append(f'<line x1="28" y1="{y-14}" x2="812" y2="{y-14}" stroke="{LINE}"/>')
        b.append(f'<circle cx="34" cy="{y+2}" r="4" fill="{c}"/>')
        b.append(t(48, y + 6, pr["state"].upper(), 8.5, fill=c, weight="bold", ls=1.2))
        repo = pr["repo"] if len(pr["repo"]) <= 34 else pr["repo"][:33] + "…"
        b.append(t(118, y + 6, repo, 11, fill=TEXT, weight="bold"))
        title = pr["title"] if len(pr["title"]) <= 54 else pr["title"][:53] + "…"
        b.append(t(352, y + 6, title, 12, SANS, BODY))
        b.append(t(812, y + 6, pr["date"], 9.5, fill=MUTED, anchor="end"))
    write("oss.svg", svg(W, H, "".join(b)))


# ───────────────────────────── README.md ─────────────────────────────
def readme(projects, spec, oss_data=None):
    def a(s):
        return escape(s, {'"': "&quot;"})
    u = f"https://github.com/{LOGIN}"
    cards = ""
    for k in range(0, len(projects), 2):
        cards += '<p align="center">\n'
        for i in range(k, min(k + 2, len(projects))):
            p = projects[i]
            cards += (f'  <a href="{u}/{a(p["url"])}"><img src="assets/repo-{i+1}.svg" width="49%" '
                      f'alt="{a(p["name"])} — {a(p["desc"])}" /></a>\n')
        cards += "</p>\n"
    arch = ""
    if spec:
        steps = " → ".join(str(s_["name"]) for s_ in spec["steps"])
        arch = (f'\n<img src="assets/architecture.svg" width="100%" '
                f'alt="{a(projects[0]["name"])} architecture: {a(steps)}" />\n')
    stack_alt = ", ".join(i for _, items in STACK for i in items)
    oss_md = ""
    if oss_data and oss_data["prs"]:
        names = ", ".join(sorted({p["repo"] for p in oss_data["prs"]}))
        oss_md = (f'\n<img src="assets/head-oss.svg" width="100%" alt="Open-source contributions" />\n\n'
                  f'<a href="https://github.com/search?q=author%3A{LOGIN}+type%3Apr+-user%3A{LOGIN}&type=pullrequests">'
                  f'<img src="assets/oss.svg" width="100%" alt="{oss_data["total"]} pull requests to open-source '
                  f'projects, including {a(names)}" /></a>\n')
    return f"""<!-- Sanjay Gangadharam · Open-Source Monograph · Edition 2026 -->
<!-- GENERATED by scripts/build.py — edit that file, not this one. Rebuilt by the workflow. -->

<p align="center">
  <a href="{u}">
    <img src="assets/hero.svg" width="100%" alt="Sanjay Gangadharam — AI, ML & forward deployed engineer building inference, retrieval and data infrastructure that holds up under load." />
  </a>
</p>

<!-- CONTACT -->
<p align="left">
  <a href="{u}"><img src="assets/pill-handle.svg" height="36" alt="GitHub @{LOGIN}" /></a>
  <a href="https://www.linkedin.com/in/{LINKEDIN}/"><img src="assets/pill-linkedin.svg" height="36" alt="LinkedIn — in/{LINKEDIN}" /></a>
  <a href="mailto:{EMAIL}"><img src="assets/pill-email.svg" height="36" alt="Email Sanjay" /></a>
  <a href="{u}?tab=repositories"><img src="assets/pill-repos.svg" height="36" alt="{STATS['repos'].split()[0]} Repositories" /></a>
</p>

<img src="assets/head-notes.svg" width="100%" alt="Field notes" />

<img src="assets/about.svg" width="100%" alt="Thesis: not merely AI-powered — computationally efficient, observable, scalable and fault-tolerant. Hands-on experience designing end-to-end RAG architectures focused on retrieval accuracy, contextual relevance, inference latency, semantic caching and reducing hallucinations. Building toward AI Engineer, ML Engineer and Forward Deployed Engineer roles." />

<img src="assets/head-repos.svg" width="100%" alt="Latest projects" />

{cards}{arch}{oss_md}
<img src="assets/head-arch.svg" width="100%" alt="Instruments" />

<img src="assets/stack.svg" width="100%" alt="Stack used across the repositories: {a(stack_alt)}." />

<img src="assets/head-activity.svg" width="100%" alt="Contribution activity" />

<img src="assets/activity.svg" width="100%" alt="Contribution grid as a space shooter game" />
"""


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


# ───────────────────────────── STACK ─────────────────────────────
def stack():
    W = 840
    b, y = [], 30
    b.append(t(28, y + 4, "PLATE V · INSTRUMENTS", 9, fill=RED, weight="bold", ls=1.5))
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


# ───────────────────────────── ACTIVITY (space shooter) ─────────────────────────────
def contributions():
    # PROFILE_TOKEN (a personal token) also counts private contributions if your
    # profile shows them; the default Actions GITHUB_TOKEN sees public ones only.
    tok = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not tok:
        return None
    q = ('query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{'
         'totalContributions weeks{contributionDays{contributionCount weekday date}}}}}}')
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
    grid, starts = [], []
    for wk in weeks:
        col = [None] * 7  # None = day outside the calendar range
        for d in wk["contributionDays"]:
            col[d["weekday"]] = d["contributionCount"]
        grid.append(col)
        starts.append(wk["contributionDays"][0]["date"])
    return grid, starts, cal["totalContributions"]


def activity():
    import datetime as dt
    W, H = 840, 268
    data = contributions()
    live = data is not None
    if live:
        counts, starts, total = data
    else:
        rnd = random.Random(42)
        counts = [[(rnd.choice([0, 0, 0, 0, 1, 1, 2, 3, 5, 8]) if rnd.random() < .45 else 0)
                   for _ in range(7)] for _ in range(53)]
        sunday = dt.date.today() - dt.timedelta(days=(dt.date.today().weekday() + 1) % 7)
        starts = [(sunday - dt.timedelta(weeks=52 - i)).isoformat() for i in range(53)]
        total = sum(v for col in counts for v in col if v)
    # GitHub-style levels: quartiles of the days that have contributions
    nz = sorted(v for col in counts for v in col if v)
    qs = [nz[int(len(nz) * f)] if nz else 1 for f in (0.25, 0.5, 0.75)]

    def lvl(v):
        if not v:
            return 0
        return 1 + sum(v > q for q in qs)

    shades = ["#2a2621", "#7a3426", "#b8452f", "#e8553f", "#ffa184"]
    gx, gy, c, sz = 76, 74, 13.4, 10.6
    T = 14.0  # seconds per sweep
    sx0, sx1 = gx - 10, gx + 53 * c
    b = [panel(W, H),
         f'<rect x="28" y="26" width="6" height="6" fill="{RED}"/>',
         t(42, 33, "SPACE SHOOTER", 9, fill=RED, weight="bold", ls=1.5),
         t(812, 33, f"@{LOGIN} · {'LIVE SVG' if live else 'DEMO GRID'}", 9, fill=MUTED, anchor="end", ls=1.2)]
    last = None
    for wi, st in enumerate(starts):  # month labels like GitHub's calendar
        m = dt.date.fromisoformat(st).strftime("%b").upper()
        if m != last and wi < 51:
            b.append(t(gx + wi * c, gy - 10, m, 8.5, fill=BODY, ls=1))
        last = m
    for lab, row in (("MON", 1), ("WED", 3), ("FRI", 5)):
        b.append(t(36, gy + row * c + 9, lab, 8.5, fill=BODY, ls=1))
    targets = 0
    for wi, col in enumerate(counts):
        cx = round(gx + wi * c, 1)
        for d, v in enumerate(col):
            if v is None:
                continue
            L = lvl(v)
            cy = round(gy + d * c, 1)
            b.append(f'<rect x="{cx}" y="{cy}" width="{sz}" height="{sz}" rx="2" fill="{shades[L]}">'
                     f'<title>{v} contribution{"s" if v != 1 else ""}</title></rect>')
            if L == 0:
                continue
            targets += 1
            delay = T * 0.9 * (cx + 5 - sx0) / (sx1 - sx0) + d * 0.04
            b.append(f'<rect class="boom" style="animation-delay:{delay:.2f}s" x="{cx-1.5}" y="{cy-1.5}" '
                     f'width="{sz+3}" height="{sz+3}" rx="3" fill="#ffffff" opacity="0"/>')
            travel = (212 - cy) / 212 * 0.035 * T
            b.append(f'<rect class="shot" style="--d:{212 - cy:.0f}px;animation-delay:{delay - travel:.2f}s" '
                     f'x="{cx+4.3}" y="{cy}" width="2" height="8" fill="#ffd2c4"/>')
    ship = (f'<g class="ship"><path d="M0 -14 L11 8 L0 3 L-11 8 Z" fill="{BG}" stroke="{TEXT}" stroke-width="1.5"/>'
            f'<path d="M0 -6 L4 4 L0 2 L-4 4 Z" fill="{RED}"/></g>')
    b.append(f'<g transform="translate({sx0} 214)">{ship}</g>')
    b.append(f'<line x1="28" y1="232" x2="812" y2="232" stroke="{LINE}"/>')
    b.append(f'<rect x="28" y="245" width="6" height="6" fill="{RED}"/>')
    src = "GITHUB GRAPHQL · REBUILT DAILY" if live else "SEEDED DEMO · SET GITHUB_TOKEN FOR LIVE"
    b.append(t(42, 252, f"{src} · {total} CONTRIBUTIONS IN THE LAST YEAR", 8.5, fill=BODY, ls=1.1))
    lx = 812 - 5 * 14 - 34
    b.append(t(lx - 6, 252, "LESS", 8.5, fill=BODY, anchor="end"))
    for k, s_ in enumerate(shades):
        b.append(f'<rect x="{lx + k*14}" y="243" width="11" height="11" rx="2" fill="{s_}"/>')
    b.append(t(lx + 5 * 14 + 2, 252, "MORE", 8.5, fill=BODY))
    dist = sx1 - sx0
    css = (f".ship{{animation:mv {T}s linear infinite}}"
           f"@keyframes mv{{0%{{transform:translateX(0)}}90%{{transform:translateX({dist:.0f}px)}}"
           f"100%{{transform:translateX(0)}}}}"
           f".shot{{opacity:0;animation:sh {T}s linear infinite}}"
           f"@keyframes sh{{0%{{opacity:1;transform:translateY(var(--d,0))}}"
           f"3.5%{{opacity:1;transform:translateY(0)}}3.6%,100%{{opacity:0}}}}"
           f".boom{{animation:bm {T}s ease-out infinite}}"
           f"@keyframes bm{{0%{{opacity:.95}}4%,100%{{opacity:0}}}}")
    write("activity.svg", svg(W, H, "".join(b), css))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    projects, live = pick_projects()
    STACK[:] = detect_stack(SCAN) or [(k, v) for k, v in FALLBACK_STACK.items()]
    hero()
    pill("pill-handle.svg", f"@{LOGIN}", True)
    contact_pill("pill-linkedin.svg", f"in/{LINKEDIN}", "linkedin")
    contact_pill("pill-email.svg", "Email me", "mail")
    pill("pill-repos.svg", f'{STATS["repos"].split()[0]} Repositories')
    head("head-notes.svg", "FIELD NOTES", "§ 01 · WHO IS BUILDING THIS")
    head("head-repos.svg", "LATEST PROJECTS", f"{len(projects):02d} MOST RECENTLY UPDATED")
    head("head-arch.svg", "INSTRUMENTS", "TOOLS USED ACROSS MY REPOSITORIES")
    head("head-activity.svg", "CONTRIBUTION ACTIVITY", f"@{LOGIN}")
    for f in os.listdir(OUT):  # drop cards from a previous, longer list
        if f.startswith("repo-") and int(f[5:-4]) > len(projects):
            os.remove(os.path.join(OUT, f))
    for i, r in enumerate(projects):
        card(i, r)
    spec = load_architecture(projects[0]) if projects else None
    if spec:
        architecture(projects[0], spec)
    elif os.path.exists(os.path.join(OUT, "architecture.svg")):
        os.remove(os.path.join(OUT, "architecture.svg"))
    oss_data = fetch_oss()
    if oss_data and oss_data["prs"]:
        head("head-oss.svg", "OPEN-SOURCE CONTRIBUTIONS", "UPSTREAM PULL REQUESTS · LIVE")
        oss(oss_data)
    else:
        for f in ("oss.svg", "head-oss.svg"):
            if os.path.exists(os.path.join(OUT, f)):
                os.remove(os.path.join(OUT, f))
    about(); stack(); activity()
    with open(os.path.join(OUT, "..", "README.md"), "w", encoding="utf-8") as f:
        f.write(readme(projects, spec, oss_data))
    print("projects:", [p["url"] for p in projects], "| live:", live, "| diagram:", bool(spec), "| PRs:", (oss_data or {}).get("total"), "| stack:", STACK)
