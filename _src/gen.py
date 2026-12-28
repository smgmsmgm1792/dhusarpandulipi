#!/usr/bin/env python3
"""Static site generator for dhusarpandulipi.in — reads the library dump and writes the site."""
import json, os, re, html, shutil, datetime as DT, unicodedata, collections

ROOT = "/home/claude/dhusarpandulipi"
SITE = "https://dhusarpandulipi.in"
B = [x["data"] | {"id": x["id"]} for x in json.load(open("/home/claude/allbooks.json"))]
CANON = json.load(open("/home/claude/appbuild/r5/canon.json"))
PINS = json.load(open("/home/claude/appbuild/r5/pins.json"))
WORLD = json.load(open("/home/claude/geo/world.json"))
CEN = json.load(open("/home/claude/geo/cen.json"))
TODAY = DT.date(2026, 12, 28)

CN = {"AL":"Albania","AR":"Argentina","AT":"Austria","AU":"Australia","BA":"Bosnia","BD":"Bangladesh","BG":"Bulgaria","BR":"Brazil","CA":"Canada","CL":"Chile","CN":"China","CO":"Colombia","CZ":"Czechia","DE":"Germany","DM":"Dominica","EG":"Egypt","ES":"Spain","FR":"France","GB":"United Kingdom","GH":"Ghana","HU":"Hungary","IE":"Ireland","IN":"India","IS":"Iceland","IT":"Italy","JM":"Jamaica","JP":"Japan","KE":"Kenya","KR":"South Korea","MX":"Mexico","MY":"Malaysia","NG":"Nigeria","NO":"Norway","NZ":"New Zealand","PE":"Peru","PH":"Philippines","PL":"Poland","PT":"Portugal","RU":"Russia","SD":"Sudan","TR":"Turkey","TT":"Trinidad","US":"United States","ZA":"South Africa"}
ST = {"finished":("Read","পড়া শেষ"),"reading":("Reading now","পড়ছি"),"paused":("Paused","থেমে আছে"),"abandoned":("Set aside","ছেড়ে দেওয়া"),"shelf":("On the shelf","তাকে আছে")}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
e = lambda s: html.escape(str(s or ""), quote=True)

def d(s):
    try: x = DT.date.fromisoformat(str(s)[:10]); return f"{x.day} {MON[x.month-1]} {x.year}"
    except Exception: return ""
RX = re.compile(r"(?:Arrived|Added|Bought|Received|Got)\s+(?:on\s+)?(\d{1,2})\s+([A-Za-z]{3})[a-z]*\.?\s+(\d{4})")
def acq(b):
    m = RX.search(b.get("summary") or "")
    if m and m.group(2).title() in MON:
        return DT.date(int(m.group(3)), MON.index(m.group(2).title())+1, int(m.group(1)))
    try: return DT.date.fromisoformat(b["createdAt"][:10])
    except Exception: return DT.date(2000,1,1)
def nrm(t):
    t = unicodedata.normalize("NFKD", str(t or "")); t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r"^(the|a|an) ", "", t); return re.sub(r"[^a-z0-9]", "", t)
def kind(b): return b.get("kind") or "book"
def cov(b): return f"/covers/{b['cover']}.jpg" if b.get("cover") and os.path.exists(f"{ROOT}/covers/{b['cover']}.jpg") else ""
BOOKS = [b for b in B if kind(b) != "magazine"]

def tile(b, cls="tile", score=True):
    c = cov(b); st = b.get("status")
    badge = ""
    if st == "reading": badge = '<span class="bdg rd">Reading</span>'
    elif st == "finished" and b.get("rating") and score: badge = f'<span class="bdg sc">{b["rating"]}</span>'
    img = (f'<img loading="lazy" src="{c}" alt="{e(b["title"])}">' if c else
           f'<div class="ph"><b>{e(b["title"])}</b><i>{e(b.get("author"))}</i></div>')
    return f'<a class="{cls}" href="/book/{b["id"]}/" title="{e(b["title"])} — {e(b.get("author"))}">{img}{badge}</a>'

CSS = open(os.path.join(os.path.dirname(__file__), "site.css")).read()
NAV = [("/", "Home", "শুরু"), ("/library/", "Library", "গ্রন্থাগার"), ("/canon/", "Canon", "তালিকা"), ("/map/", "Map", "মানচিত্র")]

def page(path, title, desc, body, og=None, active="/", extra_head="", script=""):
    url = SITE + path; og = SITE + (og or "/og.jpg")
    nav = "".join(f'<a href="{h}"{" class=on" if h==active else ""}><span>{en}</span><small>{bn}</small></a>' for h, en, bn in NAV)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="ধূসর পাণ্ডুলিপি">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#2C3B6B">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Tiro+Bangla:ital@0;1&family=Anek+Bangla:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={VER}">{extra_head}</head><body>
<header class="top"><a class="brand" href="/"><b>ধূসর পাণ্ডুলিপি</b><small>A reader's journal &amp; home library</small></a><nav>{nav}</nav></header>
<main>{body}</main>
<footer><p><b>ধূসর পাণ্ডুলিপি</b> · the reading journal and home library of Soumya Mukherjee, Kolkata.</p><p class="mut">Updated {d(TODAY)} · {len(BOOKS)} books on the shelves</p></footer>
{script}</body></html>"""
    out = ROOT + path + ("index.html" if path.endswith("/") else "")
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "w").write(doc)

VER = TODAY.strftime("%Y%m%d")

# ---------- derived ----------
read = sorted([b for b in BOOKS if b.get("status") == "finished"], key=lambda b: b.get("end") or "", reverse=True)
reading = [b for b in BOOKS if b.get("status") == "reading"]
owned = [b for b in BOOKS if b.get("owned")]
recent = sorted(owned, key=acq, reverse=True)
countries = collections.Counter(b.get("country") for b in BOOKS if b.get("country"))
quotes = sorted([(q, b) for b in BOOKS for q in (b.get("quotes") or []) if q.get("text")], key=lambda x: x[0].get("date") or "", reverse=True)
read26 = [b for b in read if (b.get("end") or "").startswith("2026")]

def pg(p):
    p=str(p or "").strip()
    return e(("p. "+p) if p[:1].isdigit() else p)
def pbar(pct): return f'<div class="bar"><i style="width:{pct}%"></i></div>'

# ---------- HOME ----------
def home():
    h = ['<section class="intro"><h1>Books read, books waiting,<br>and what they left behind.</h1><p class="bn">যা পড়েছি, যা পড়ব, আর পড়ার পরে যা থেকে যায়।</p></section>']
    for b in reading:
        p = b.get("progress") or {}
        q = next((q for q in reversed(b.get("quotes") or []) if q.get("text")), None)
        h.append(f'''<section class="now"><div class="ncov">{tile(b,"tile big")}</div><div class="nbody">
<div class="eyebrow">Reading now · এখন পড়ছি</div><h2><a href="/book/{b["id"]}/">{e(b["title"])}</a></h2><p class="au">{e(b.get("author"))}</p>
{pbar(p.get("pct",0))}<p class="mono">Page {p.get("page","–")} of {p.get("of","–")} · {p.get("pct",0)}% · updated {d(p.get("date"))}</p>
{f'<blockquote>{e(q["text"])}<cite>{pg(q.get("page"))}</cite></blockquote>' if q else ""}
{'<p><a class="btn" href="/book/'+b["id"]+'/#companions">Companion: cowboy &amp; horse lexicon (PDF)</a></p>' if b.get("companions") else ""}</div></section>''')
    stats = [(len(BOOKS), "books in the library", "বই"), (len(read26), "finished in 2026", "পড়া শেষ"), (len(countries), "countries of authors", "দেশ"), (len(quotes), "quotes kept", "উদ্ধৃতি")]
    h.append('<section class="nums">' + "".join(f'<div><b>{n}</b><span>{t}</span><small>{bn}</small></div>' for n, t, bn in stats) + "</section>")
    h.append('<section><div class="sh"><h2>Recently arrived <small>নতুন এসেছে</small></h2><a href="/library/?sort=recent">See all →</a></div><div class="row">' + "".join(tile(b) for b in recent[:14]) + "</div></section>")
    h.append('<section><div class="sh"><h2>Recently finished <small>সদ্য পড়া</small></h2><a href="/library/?status=finished">All read →</a></div><div class="fin">')
    for b in read[:8]:
        h.append(f'<a class="frow" href="/book/{b["id"]}/">{tile(b,"tile sm",False).replace("<a ","<span ").replace("</a>","</span>")}<span class="ft"><b>{e(b["title"])}</b><i>{e(b.get("author"))}</i><small>{d(b.get("end"))}</small></span>{f"<span class=score>{b["rating"]}<small>/100</small></span>" if b.get("rating") else ""}</a>')
    h.append("</div></section>")
    if quotes:
        h.append('<section><div class="sh"><h2>From the margins <small>উদ্ধৃতি</small></h2></div><div class="qs">' + "".join(
            f'<figure><blockquote>{e(q["text"])}</blockquote><figcaption><a href="/book/{b["id"]}/">{e(b["title"])}</a> · {e(q.get("who") or b.get("author"))}</figcaption></figure>' for q, b in quotes[:4]) + "</div></section>")
    ci = canon_index(); tot = sum(len(p["items"]) for p in CANON); have = sum(1 for p in CANON for i in p["items"] if ci.get(key(i["t"])))
    rd = sum(1 for p in CANON for i in p["items"] if (ci.get(key(i["t"])) or {}).get("status") == "finished")
    h.append(f'''<section class="duo"><a class="card" href="/canon/"><div class="eyebrow">The Canon · তালিকা</div><h3>{tot} novels, period by period</h3><p>A personal map of the novels worth owning — from the Tale of Genji to this decade. {have} already on the shelf, {rd} read.</p>{pbar(round(have*100/tot))}</a>
<a class="card" href="/map/"><div class="eyebrow">Around the world · মানচিত্র</div><h3>Authors from {len(countries)} countries</h3><p>Every author on the shelves, pinned to where they were born.</p>{world_svg(mini=True)}</a></section>''')
    page("/", "ধূসর পাণ্ডুলিপি — a reader's journal & home library", f"Reading journal and home library: {len(BOOKS)} books, reviews, quotes and a canon of the novel. Now reading: " + ", ".join(b["title"] for b in reading), "".join(h))

# ---------- LIBRARY ----------
def library():
    tiles = []
    for b in sorted(BOOKS, key=acq, reverse=True):
        a = acq(b)
        tiles.append(tile(b).replace('<a class="tile"', f'<a class="tile" data-s="{b.get("status")}" data-l="{b.get("lang")}" data-g="{b.get("genre") or ""}" data-a="{a.isoformat()}" data-r="{b.get("rating") or 0}" data-t="{e(nrm(b["title"]) or b["title"])}" data-au="{e((b.get("author") or "").split()[-1] if b.get("author") else "")}" data-q="{e((b["title"]+" "+(b.get("author") or "")).lower())}"', 1))
    c = collections.Counter(b.get("status") for b in BOOKS)
    body = f'''<section class="lhead"><h1>The library <small>গ্রন্থাগার</small></h1><p class="mut"><span id="cnt">{len(BOOKS)}</span> books</p></section>
<section class="filters"><input id="q" type="search" placeholder="Search title or author · বই বা লেখক খুঁজুন">
<div class="chips" data-k="status"><button data-v="" class="on">All</button><button data-v="finished">Read · {c["finished"]}</button><button data-v="reading">Reading</button><button data-v="shelf">On the shelf · {c["shelf"]}</button></div>
<div class="chips" data-k="lang"><button data-v="" class="on">Any language</button><button data-v="bn">বাংলা</button><button data-v="en">English</button></div>
<div class="chips" data-k="genre"><button data-v="" class="on">All kinds</button><button data-v="fiction">Fiction</button><button data-v="nonfiction">Non-fiction</button></div>
<div class="chips" data-k="sort"><button data-v="recent" class="on">Newest arrivals</button><button data-v="author">Author</button><button data-v="title">Title</button><button data-v="score">Score</button></div></section>
<section class="grid" id="grid">{"".join(tiles)}</section>'''
    page("/library/", "The library — ধূসর পাণ্ডুলিপি", f"All {len(BOOKS)} books in the home library, in Bengali and English.", body, active="/library/", script='<script src="/assets/lib.js?v=' + VER + '"></script>')

# ---------- BOOK PAGES ----------
def paras(t): return "".join(f"<p>{e(x).replace(chr(10),'<br>')}</p>" for x in re.split(r"\n\s*\n", t.strip()) if x.strip())
def book(b):
    c = cov(b); st = b.get("status") or "shelf"; en, bn = ST.get(st, ST["shelf"])
    meta = [x for x in [e(CN.get(b.get("country"), "")), (f"first published {b['pub']}" if b.get("pub") else ""), ("Bengali" if b.get("lang") == "bn" else "English"), ("Fiction" if b.get("genre") == "fiction" else "Non-fiction" if b.get("genre") == "nonfiction" else ""), " · ".join(b.get("formats") or [])] if x]
    dates = []
    if b.get("start"): dates.append(f"started {d(b['start'])}")
    if b.get("end"): dates.append(f"finished {d(b['end'])}")
    if b.get("owned") and st != "finished": dates.append(f"on the shelf since {d(acq(b))}")
    h = [f'''<article class="book"><div class="bcov">{f'<img src="{c}" alt="Cover of {e(b["title"])}">' if c else f'<div class="ph big"><b>{e(b["title"])}</b><i>{e(b.get("author"))}</i></div>'}</div>
<div class="bmeta"><div class="eyebrow st-{st}">{en} · {bn}</div><h1>{e(b["title"])}</h1><p class="au">{e(b.get("author"))}</p><p class="mut">{" · ".join(meta)}</p>
{f'<div class="bigscore"><b>{b["rating"]}</b><span>/100</span></div>' if b.get("rating") else ""}<p class="mono">{" · ".join(dates)}</p>''']
    if st == "reading" and b.get("progress"):
        p = b["progress"]; h.append(f'{pbar(p.get("pct",0))}<p class="mono">Page {p.get("page")} of {p.get("of")} · {p.get("pct")}% · {d(p.get("date"))}</p>')
    h.append("</div></article>")
    if b.get("fbText"):
        h.append(f'<section class="review"><h2>Review <small>পাঠ প্রতিক্রিয়া</small></h2>{paras(b["fbText"])}{f"<p><a class=btn href={e(b["fbUrl"])} rel=noopener target=_blank>Read the original post on Facebook ↗</a></p>" if b.get("fbUrl") else ""}</section>')
    elif b.get("summary"):
        h.append(f'<section class="review"><h2>Notes <small>টীকা</small></h2>{paras(b["summary"])}</section>')
    if b.get("contents"):
        h.append('<section><h2>Contents <small>সূচি</small></h2><ul class="cont">' + "".join(f"<li>{e(x if isinstance(x,str) else x.get('title') or x.get('t'))}</li>" for x in b["contents"]) + "</ul></section>")
    if b.get("quotes"):
        h.append('<section><h2>Quotes <small>উদ্ধৃতি</small></h2><div class="qs">' + "".join(f'<figure><blockquote>{e(q["text"])}</blockquote><figcaption>{pg(q.get("page"))}{" · "+e(q["note"]) if q.get("note") else ""}</figcaption></figure>' for q in b["quotes"] if q.get("text")) + "</div></section>")
    if b.get("companions"):
        h.append('<section id="companions"><h2>Companions <small>সহায়িকা</small></h2>')
        for cpn in b["companions"]:
            fn = slug(cpn["title"]) + ".pdf"; src = COMP_PDF.get(cpn.get("pdf"))
            if src: os.makedirs(f"{ROOT}/companions", exist_ok=True); shutil.copy(src, f"{ROOT}/companions/{fn}")
            h.append(f'<div class="comp"><div><b>{e(cpn["title"])}</b><p class="mut">{e(cpn.get("sub"))}</p></div>{f"<a class=btn href=/companions/{fn} download>Download PDF</a>" if src else ""}</div>')
        h.append("</section>")
    if b.get("words"):
        h.append(f'<section><details class="words"><summary><h2>Word list <small>শব্দকোষ</small> <span class="mut">· {len(b["words"])} words</span></h2></summary><dl>' + "".join(f'<div><dt>{e(w.get("word"))}</dt><dd>{e(w.get("meaning"))}{" <span class=bn>"+e(w["bn"])+"</span>" if w.get("bn") else ""}</dd></div>' for w in b["words"]) + "</dl></details></section>")
    if b.get("characters"):
        h.append('<section><h2>Characters <small>চরিত্র</small></h2><dl class="chars">' + "".join(f'<div><dt>{e(x["name"])}</dt><dd>{e(x.get("who"))}</dd></div>' for x in b["characters"]) + "</dl></section>")
    if b.get("discussion"):
        h.append('<section><h2>Discussion notes <small>আলোচনা</small></h2>' + "".join(f'<div class="disc"><span class="mono">{d(x.get("date"))}</span>{paras(x.get("text",""))}</div>' for x in b["discussion"]) + "</section>")
    more = [x for x in BOOKS if x["id"] != b["id"] and x.get("author") and x.get("author") == b.get("author")]
    if more: h.append(f'<section><h2>More by {e(b.get("author"))}</h2><div class="row">' + "".join(tile(x) for x in more[:12]) + "</div></section>")
    desc = (f"{b.get('rating')}/100 · " if b.get("rating") else "") + f"{b['title']} by {b.get('author')}. " + re.sub(r"\s+", " ", (b.get("fbText") or b.get("summary") or ""))[:160]
    page(f"/book/{b['id']}/", f"{b['title']} — {b.get('author')} · ধূসর পাণ্ডুলিপি", desc, "".join(h), og=c or None, active="/library/")

def slug(t): return re.sub(r"[^a-z0-9]+", "-", nrm_keep(t)).strip("-")
def nrm_keep(t): return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
COMP_PDF = {"1fd1a03d4ec4b955ed1af2ec1f42a027": "/mnt/user-data/outputs/Lonesome-Dove-Cowboy-and-Horse-Lexicon.pdf"}

# ---------- CANON ----------
ALIAS = {nrm("Moby-Dick"): nrm("Moby Dick, or The Whale")}
def key(t): return ALIAS.get(nrm(t), nrm(t))
def canon_index():
    m = {}
    for b in BOOKS:
        k = nrm(b["title"]); o = m.get(k)
        if not o or (b.get("status") == "finished" and o.get("status") != "finished"): m[k] = b
    return m
def canon():
    ci = canon_index(); h = ['<section class="lhead"><h1>The Canon <small>তালিকা</small></h1><p>A long list of novels worth owning, built period by period: for 2000–2026, the strongest English-language novel of each year and its runner-up; then ten landmarks in translation; then twenty for each earlier twenty-year span, and the essential classics before 1900. Supernatural and fantasy are left out by choice; Bengali books are deliberately not ranked here. Covers mark the ones already on the shelf.</p></section>']
    h.append('<nav class="pnav">' + "".join(f'<a href="#{p["id"]}">{e(p["n"])}</a>' for p in CANON) + "</nav>")
    for p in CANON:
        items = p["items"]; have = [i for i in items if ci.get(key(i["t"]))]
        h.append(f'<section id="{p["id"]}" class="period"><div class="sh"><h2>{e(p["n"])} <small>{e(p["s"])}</small></h2><span class="mono">{len(have)} / {len(items)} on the shelf</span></div>{pbar(round(len(have)*100/len(items)))}<div class="cgrid">')
        for i in items:
            b = ci.get(key(i["t"]))
            role = f'<span class="role">{e(i["y"])}{" · "+e(i["r"]) if i.get("r") else ""}</span>'
            if b:
                st = b.get("status"); lab = {"finished": "Read", "reading": "Reading"}.get(st, "On the shelf")
                h.append(f'<a class="cc own" href="/book/{b["id"]}/">{tile(b,"tile",False).replace("<a ","<span ").replace("</a>","</span>")}<span class="cb {st}">{lab}</span>{role}<b>{e(i["t"])}</b><i>{e(i["a"])} · {e(CN.get(i["c"], i["c"]))}</i></a>')
            else:
                h.append(f'<div class="cc" tabindex="0"><div class="cph"><b>{e(i["t"])}</b><i>{e(i["a"])}</i></div>{role}<b>{e(i["t"])}</b><i>{e(i["a"])} · {e(CN.get(i["c"], i["c"]))}{" · "+e(i["l"]) if i.get("l") and i.get("l")!="English" else ""}</i><p class="why">{e(i.get("w"))}</p></div>')
        h.append("</div></section>")
    page("/canon/", "The Canon — ধূসর পাণ্ডুলিপি", "A personal canon of the novel, period by period, marking what's already on the shelf.", "".join(h), active="/canon/")

# ---------- MAP ----------
def pins():
    out = []; seen = collections.defaultdict(int)
    for b in BOOKS:
        a = b.get("author"); cc = b.get("country")
        if not a or not cc: continue
        if a in PINS: x, y, place = PINS[a]
        elif cc == "IN" and b.get("lang") == "bn": x, y = PINS["__KOL"][:2]; place = "Kolkata"
        elif cc == "BD": x, y = PINS["__DHA"][:2]; place = "Dhaka"
        elif cc in CEN: x, y = CEN[cc]; place = CN.get(cc, cc)
        else: continue
        out.append((a, x, y, place, cc))
    return out
def world_svg(mini=False):
    pa = []
    for cc, dpath in WORLD.items():
        n = countries.get(cc, 0); cls = "c3" if n >= 20 else "c2" if n >= 5 else "c1" if n else ""
        pa.append(f'<path d="{dpath}" class="{cls}"><title>{e(CN.get(cc, cc))}{f" · {n} books" if n else ""}</title></path>' if not mini else f'<path d="{dpath}" class="{cls}"/>')
    pts = {};
    for a, x, y, place, cc in pins():
        pts.setdefault(a, (x, y, place, cc))
    # spiral-jitter identical points
    buck = collections.defaultdict(list)
    for a, (x, y, place, cc) in pts.items(): buck[(round(x), round(y))].append((a, x, y, place))
    circ = []
    import math
    for (bx, by), lst in buck.items():
        for k, (a, x, y, place) in enumerate(sorted(lst)):
            if k: r = 1.6 * math.sqrt(k); t = k * 2.4; x += r * math.cos(t); y += r * math.sin(t)
            circ.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.6 if mini else 2.2}">' + ("" if mini else f"<title>{e(a)} — {e(place)}</title>") + "</circle>")
    return f'<svg class="world{" mini" if mini else ""}" viewBox="0 0 960 470" role="img" aria-label="World map of authors"><g class="land">{"".join(pa)}</g><g class="pins">{"".join(circ)}</g></svg>'
def mappage():
    authors = collections.defaultdict(set)
    for b in BOOKS:
        if b.get("country") and b.get("author"): authors[b["country"]].add(b["author"])
    rows = "".join(f'<div class="crow"><b>{e(CN.get(cc, cc))}</b><span class="mono">{n} book{"s" if n>1 else ""}</span><p>{e(", ".join(sorted(authors[cc])[:12]))}{" …" if len(authors[cc])>12 else ""}</p></div>' for cc, n in countries.most_common())
    body = f'''<section class="lhead"><h1>Around the world <small>মানচিত্র</small></h1><p>{len(countries)} countries, {len({b.get("author") for b in BOOKS if b.get("author")})} authors. Each dot is an author, placed at their birthplace where known; Bengali writers cluster around Kolkata and Dhaka. Hover or tap a dot to see who it is.</p></section>
<section class="mapwrap">{world_svg()}<p class="key"><span class="k c1"></span>1–4 books <span class="k c2"></span>5–19 <span class="k c3"></span>20+ <span class="k dot"></span>author</p></section>
<section class="clist">{rows}</section>'''
    page("/map/", "Around the world — ধূসর পাণ্ডুলিপি", f"Authors from {len(countries)} countries on one map.", body, active="/map/", script=MAPJS)

MAPJS = """<div id="tip"></div><script>(function(){var t=document.getElementById("tip");document.querySelectorAll(".world .pins circle").forEach(function(c){var s=c.querySelector("title").textContent;c.addEventListener("click",function(ev){t.textContent=s;t.style.display="block";t.style.left=Math.min(ev.clientX+10,innerWidth-t.offsetWidth-8)+"px";t.style.top=(ev.clientY-36)+"px";ev.stopPropagation()})});document.addEventListener("click",function(){t.style.display="none"})})();</script>"""
# ---------- 404 / misc ----------
def misc():
    page("/404.html", "Not found — ধূসর পাণ্ডুলিপি", "Page not found", '<section class="lhead"><h1>This page isn\'t on the shelf.</h1><p><a class="btn" href="/library/">Browse the library</a></p></section>')
    open(f"{ROOT}/CNAME", "w").write("dhusarpandulipi.in\n"); open(f"{ROOT}/.nojekyll", "w").write("")
    open(f"{ROOT}/favicon.svg", "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#2C3B6B"/><text x="32" y="45" font-size="38" text-anchor="middle" fill="#ECEAE5" font-family="serif">ধ</text></svg>')
    open(f"{ROOT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    urls = ["/", "/library/", "/canon/", "/map/"] + [f"/book/{b['id']}/" for b in BOOKS]
    open(f"{ROOT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>")

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/assets", exist_ok=True)
    shutil.rmtree(f"{ROOT}/book", ignore_errors=True)
    open(f"{ROOT}/assets/site.css", "w").write(CSS)
    shutil.copy(os.path.join(os.path.dirname(__file__), "lib.js"), f"{ROOT}/assets/lib.js")
    home(); library(); canon(); mappage(); misc()
    for b in BOOKS: book(b)
    print("pages:", len(BOOKS) + 5)
