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
TODAY = DT.date.today()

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
NAV = [("/", "Home", "শুরু"), ("/library/", "Library", "গ্রন্থাগার"), ("/reviews/", "Reviews", "পাঠ প্রতিক্রিয়া"), ("/timeline/", "Timeline", "সময়রেখা"), ("/canon/", "Canon", "তালিকা"), ("/map/", "Map", "মানচিত্র"), ("/stats/", "Stats", "পরিসংখ্যান")]

def page(path, title, desc, body, og=None, active="/", extra_head="", script=""):
    url = SITE + path; og = SITE + (og or "/og.jpg")
    nav = "".join(f'<a href="{h}"{" class=on" if h==active else ""}><span>{en}</span><small>{bn}</small></a>' for h, en, bn in NAV)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="ধূসর পাণ্ডুলিপি">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#2C3B6B">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/manifest.webmanifest"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="ধূসর পাণ্ডুলিপি">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Tiro+Bangla:ital@0;1&family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400&family=Noto+Serif+Bengali:wght@400;600&family=Anek+Bangla:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={VER}">{extra_head}</head><body>
<header class="top"><a class="brand" href="/"><svg class="logo" viewBox="0 0 100 100" aria-hidden="true"><path class="ln" d="M50 8 L74 36 L66 70 H34 L26 36 Z"/><path class="ls" d="M50 8 V52"/><circle class="lh" cx="50" cy="54" r="4.5"/><rect class="l1" x="30" y="74" width="40" height="8" rx="2"/><rect class="l2" x="30" y="85" width="40" height="7" rx="2"/></svg><span><b>ধূসর পাণ্ডুলিপি</b><small>A reader's journal &amp; home library</small></span></a><nav>{nav}</nav></header>
<main>{body}</main>
<footer><svg class="logo" viewBox="0 0 100 100" aria-hidden="true"><path class="ln" d="M50 8 L74 36 L66 70 H34 L26 36 Z"/><path class="ls" d="M50 8 V52"/><circle class="lh" cx="50" cy="54" r="4.5"/><rect class="l1" x="30" y="74" width="40" height="8" rx="2"/><rect class="l2" x="30" y="85" width="40" height="7" rx="2"/></svg><div><p><b>ধূসর পাণ্ডুলিপি</b></p><p>The reading journal and home library of Soumya Mukherjee, Kolkata.</p><p>Last updated {d(TODAY)}, with {len(BOOKS)} books on the shelves.</p></div></footer>
{script}<script>if("serviceWorker" in navigator)navigator.serviceWorker.register("/sw.js",{{updateViaCache:"none"}}).then(function(r){{r.update()}});</script></body></html>"""
    out = ROOT + path + ("index.html" if path.endswith("/") else "")
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "w").write(doc)

DOSS_DIR = "/home/claude/dossier_store"
def dossier(b):
    """Copy the book's dossier PDF + first-page thumbnail into the site; return (pdf_url, thumb_url, pages) or None."""
    src = f"{DOSS_DIR}/{b['id']}.pdf"
    if not os.path.exists(src): return None
    os.makedirs(f"{ROOT}/dossiers", exist_ok=True)
    shutil.copy(src, f"{ROOT}/dossiers/{b['id']}.pdf")
    th = [f for f in os.listdir(DOSS_DIR) if f.startswith(b['id']) and f.endswith('.png')]
    if th:
        from PIL import Image
        Image.open(f"{DOSS_DIR}/{th[0]}").convert("L").save(f"{ROOT}/dossiers/{b['id']}.jpg", quality=82)
    n = len(re.findall(rb"/Type\s*/Page[^s]", open(src, "rb").read()))
    return (f"/dossiers/{b['id']}.pdf", f"/dossiers/{b['id']}.jpg" if th else "", n)

VER = DT.datetime.now().strftime("%Y%m%d%H%M")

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
def upnext():
    ids = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "upnext.json")))
    by = {b["id"]: b for b in BOOKS}
    q = [by[i] for i in ids if i in by and by[i].get("status") not in ("finished", "reading")]
    if not q: return ""
    items = "".join(f'<li><span class="un">{n}</span>{tile(b, score=False)}<div><a href="/book/{b["id"]}/"><b>{e(b["title"])}</b></a><i>{e(b.get("author") or "")}</i>{f"<p>{e(excerpt(blurb(b), 150).replace(chr(46)*4, chr(8230)).replace(chr(46)+chr(8230), chr(8230)))}</p>" if blurb(b) else ""}</div></li>' for n, b in enumerate(q, 1))
    return f'<section class="upnext"><h2>Up next <small>পরের পাঠ</small></h2><ol>{items}</ol></section>'

def home():
    h = ['<section class="mast"><h1>ধূসর পাণ্ডুলিপি</h1><p class="epi">আবার আসিব ফিরে ধানসিড়িটির তীরে — এই বাংলায়</p><p class="by">The reading journal and home library of Soumya Mukherjee, Kolkata</p><div class="orn">✦</div></section>']
    h.append(nowsection())
    h.append(slider())
    h.append(upnext())
    h.append(f'<p class="tally"><b>{len(BOOKS)}</b> books on the shelves, <b>{len(read26)}</b> finished this year, written by authors from <b>{len(countries)}</b> countries, with <b>{len(quotes)}</b> lines copied into the margins. <a href="/stats/">More numbers</a></p>')
    h.append('<section><div class="sh"><h2>Recently arrived <small>নতুন এসেছে</small></h2><a href="/library/?sort=recent">The whole library</a></div><div class="shelf"><div class="row">' + "".join(tile(b) for b in recent[:14]) + "</div></div></section>")
    h.append('<section><div class="sh"><h2>Recently finished <small>সদ্য পড়া</small></h2><a href="/reviews/">Read the reviews</a></div><table class="ledger"><tbody>')
    for b in read[:8]:
        cv = tile(b, "tile", False).replace("<a ", "<span ").replace("</a>", "</span>")
        sc = f'<td class="sc">{b["rating"]}<small>/100</small></td>' if b.get("rating") else '<td class="sc"></td>'
        h.append(f'<tr><td class="dt">{d(b.get("end"))}</td><td class="cv"><a href="/book/{b["id"]}/" tabindex="-1">{cv}</a></td><td class="tt"><a href="/book/{b["id"]}/">{e(b["title"])}</a><i>{e(b.get("author"))}</i></td>{sc}</tr>')
    h.append("</tbody></table></section>")
    if quotes:
        h.append('<section><div class="sh"><h2>From the margins <small>উদ্ধৃতি</small></h2></div><div class="qs">' + "".join(
            f'<figure><blockquote>{e(q["text"])}</blockquote><figcaption><a href="/book/{b["id"]}/">{e(b["title"])}</a> · {e(q.get("who") or b.get("author"))}</figcaption></figure>' for q, b in quotes[:4]) + "</div></section>")
    ci = canon_index(); tot = sum(len(p["items"]) for p in CANON); have = sum(1 for p in CANON for i in p["items"] if ci.get(key(i["t"])))
    rd = sum(1 for p in CANON for i in p["items"] if (ci.get(key(i["t"])) or {}).get("status") == "finished")
    h.append(f'''<section class="duo"><a class="card" href="/canon/"><div class="eyebrow">The Canon</div><h3>{tot} novels, period by period</h3><p>A personal map of the novels worth owning — from the Tale of Genji to this decade. {have} already on the shelf, {rd} read.</p>{pbar(round(have*100/tot))}</a>
<a class="card" href="/map/"><div class="eyebrow">Around the world</div><h3>Authors from {len(countries)} countries</h3><p>Every author on the shelves, pinned to where they were born.</p>{world_svg(mini=True)}</a></section>''')
    page("/", "ধূসর পাণ্ডুলিপি — a reader's journal & home library", f"Reading journal and home library: {len(BOOKS)} books, reviews, quotes and a canon of the novel. Now reading: " + ", ".join(b["title"] for b in reading), "".join(h), script=SLIDEJS)

STAMP = '<picture class="stamp" title="From the shelf of Soumya &amp; Prajna"><source srcset="/assets/stamp-light.webp" media="(prefers-color-scheme: dark)"><img src="/assets/stamp.webp" alt="Stamp: From the Shelf of Soumya &amp; Prajna" loading="lazy"></picture>'
COPIES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "copies")
def copy_photo(b):
    f = f"{COPIES}/{b['id']}.jpg"
    if not os.path.exists(f): return ""
    os.makedirs(f"{ROOT}/copies", exist_ok=True); shutil.copy(f, f"{ROOT}/copies/{b['id']}.jpg")
    return f"/copies/{b['id']}.jpg"
BLURBS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "blurbs.json")))
def blurb(b):
    return BLURBS.get(b["id"], "")
def excerpt(t, n=220):
    t = re.sub(r"\s+", " ", t or "").strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"
def slide(b, eyebrow, inner):
    c = cov(b)
    bg = f'<div class="sbg" style="background-image:url({c})"></div>' if c else '<div class="sbg"></div>'
    return f'<div class="slide">{bg}<a class="scov" href="/book/{b["id"]}/">{tile(b,"tile big",False).replace("<a ","<span ").replace("</a>","</span>")}</a><div class="sbody"><div class="eyebrow">{eyebrow}</div><h2><a href="/book/{b["id"]}/">{e(b["title"])}</a></h2><p class="au">{e(b.get("author"))}</p>{inner}</div></div>'
FMT = {"print": "Print", "ebook": "Kindle", "audio": "Audible"}
def fmts(b): return " · ".join(FMT.get(f, f) for f in ["print", "ebook", "audio"] if f in (b.get("formats") or []))
def _dt(s):
    p = pd(s) if s else None
    return DT.date(*p) if p and p[1] and p[2] else None
def rstats(b):
    """Reading statistics for a book in progress."""
    p = b.get("progress") or {}; of = p.get("of") or 0; pg = p.get("page") or 0
    st = _dt(b.get("start")); last = _dt(p.get("date")) or TODAY
    log = sorted(b.get("plog") or [], key=lambda x: x["d"])
    days = (last - st).days + 1 if st else len(log) or 1
    pace = pg / days if days else 0
    left = max(0, of - pg)
    eta = last + DT.timedelta(days=-(-left // max(1, round(pace)))) if pace and left else None
    daily, prev, cur = [], 0, st
    bymap = {x["d"]: x["p"] for x in log}
    if st:
        while cur <= last:
            k = cur.isoformat(); v = bymap.get(k)
            daily.append((cur, (v - prev) if v is not None else 0)); prev = v if v is not None else prev; cur += DT.timedelta(days=1)
    best = max(daily, key=lambda x: x[1]) if daily else None
    return dict(page=pg, of=of, pct=p.get("pct") or (round(pg * 100 / of) if of else 0), days=days, pace=pace, left=left, eta=eta, daily=daily, best=best, last=last, start=st)

def nowcard(b, href=None, btn=None):
    r = rstats(b)
    q = next((q for q in reversed(b.get("quotes") or []) if len(q.get("text") or "") > 60), None)
    eta = f"likely finish <b>{r['eta'].day} {MON[r['eta'].month-1]}</b>" if r["eta"] else ""
    return f'''<a class="nowcard" href="{href or "/now/#" + b["id"]}"><div class="ncov">{tile(b, "tile big", False).replace("<a ", "<span ").replace("</a>", "</span>")}</div>
<div class="nbody"><div class="eyebrow">Reading now · এখন পড়ছি</div><h2>{e(b["title"])}</h2><p class="au">{e(b.get("author"))}</p>
{pbar(r["pct"])}<p class="nstat"><b>{r["pct"]}%</b> · page {r["page"]} of {r["of"]} · day {r["days"]} · about {round(r["pace"])} pages a day{" · " + eta if eta else ""}</p>
{f"<blockquote>{e(excerpt(q['text'], 170))}</blockquote>" if q else ""}
<span class="ncta">{btn or "Open the reading diary — " + str(len(b.get("quotes") or [])) + " quotes, " + str(len(b.get("words") or [])) + " words, daily pages"}</span></div></a>'''

def nowsection():
    if not reading: return ""
    return '<section class="now">' + "".join(nowcard(b) for b in reading) + "</section>"

def nowpage():
    h = ['<section class="lhead"><h1>Reading now <small>এখন পড়ছি</small></h1><p class="mut">The book on the bedside table, day by day: pages read, lines kept and words looked up.</p></section>']
    if not reading: h.append("<p>Nothing on the go right now.</p>")
    for b in reading:
        r = rstats(b)
        h.append(f'<section class="nowpage" id="{b["id"]}">' + nowcard(b, f"/book/{b['id']}/", "Open the book page"))
        tiles = [(f"{r['page']}", "pages read"), (f"{r['left']}", "pages left"), (f"{r['days']}", "days reading"), (f"{round(r['pace'])}", "pages a day, on average"),
                 ((f"{r['best'][1]}" if r["best"] else "–"), (f"best day, {d(r['best'][0].isoformat())}" if r["best"] else "best day")),
                 ((f"{r['eta'].day} {MON[r['eta'].month-1]}" if r["eta"] else "–"), "likely finish at this pace")]
        h.append('<div class="ntiles">' + "".join(f'<div><b>{v}</b><span>{e(l)}</span></div>' for v, l in tiles) + "</div>")
        if r["daily"]:
            m = max(1, max(c for _, c in r["daily"]))
            h.append('<div class="scard"><h2>Pages read each day</h2><p class="mut">From the first page, started ' + d(r["start"].isoformat()) + '</p><div class="vb">' + "".join(
                f'<div class="c" title="{d(dt.isoformat())}: {c} pages"><span class="n">{c or ""}</span><div class="bar{" hot" if r["best"] and dt == r["best"][0] else ""}{" z" if not c else ""}" style="height:{max(4, c/m*140) if c else 2}px"></div><span class="x">{dt.day} {MON[dt.month-1]}</span></div>' for dt, c in r["daily"]) + "</div></div>")
        qs = [q for q in (b.get("quotes") or []) if q.get("text")]
        if qs:
            h.append(f'<div class="scard"><h2>Lines kept <small>উদ্ধৃতি · {len(qs)}</small></h2><div class="nq">' + "".join(
                f'<figure><blockquote>{e(q["text"])}</blockquote><figcaption>{e(str(q.get("page") or ""))}{" · " + d(q.get("date")) if q.get("date") else ""}</figcaption></figure>' for q in reversed(qs)) + "</div></div>")
        ws = b.get("words") or []
        if ws:
            h.append(f'<div class="scard"><h2>Words looked up <small>শব্দ · {len(ws)}</small></h2><dl class="nw">' + "".join(
                f'<div><dt>{e(w.get("word",""))}</dt><dd>{e(w.get("meaning",""))}{(" <span class=bn>" + e(w["bn"]) + "</span>") if w.get("bn") else ""}</dd></div>' for w in ws) + "</dl></div>")
        h.append("</section>")
    page("/now/", "Reading now — ধূসর পাণ্ডুলিপি", "What Soumya is reading now: progress, pages a day, quotes kept and words looked up.", "".join(h))

def slider():
    sl = []
    for b in read[:6]:
        st, en = _dt(b.get("start")), _dt(b.get("end"))
        dur = (en - st).days + 1 if st and en else None
        meta = " · ".join(x for x in [(f"Started {d(b.get('start'))}" if st else ""), (f"{dur} day{'s' if dur != 1 else ''}" if dur else ""), fmts(b), (f"{len(b.get('quotes'))} quotes kept" if b.get("quotes") else "")] if x)
        sl.append(slide(b, f"Finished {d(b.get('end'))} · পড়া শেষ", (f'<div class="bigscore"><b>{b["rating"]}</b><span>/100</span></div>' if b.get("rating") else "") + (f'<p class="mono">{e(meta)}</p>' if meta else "") + f'<p class="sx">{e(excerpt(b.get("fbText") or blurb(b) or b.get("summary")))}</p><p><a class="btn" href="{('/reviews/#'+b['id']) if b.get('fbText') else '/book/'+b['id']+'/'}">{'Read the review' if b.get('fbText') else 'Open the book'}</a></p>'))
    dots = "".join(f'<button aria-label="Slide {i+1}"{" class=on" if i==0 else ""}></button>' for i in range(len(sl)))
    return f'<section class="slider" id="slider"><div class="sltitle">Recently read · সদ্য পড়া</div><div class="track">{"".join(sl)}</div><button class="arr prev" aria-label="Previous">‹</button><button class="arr next" aria-label="Next">›</button><div class="dots">{dots}</div></section>'

SLIDEJS = """<script>(function(){var s=document.getElementById("slider");if(!s)return;var t=s.querySelector(".track"),n=t.children.length,i=0,d=s.querySelectorAll(".dots button"),tm;
function go(k){i=(k+n)%n;t.style.transform="translateX(-"+i*100+"%)";d.forEach(function(b,j){b.classList.toggle("on",j===i)})}
function auto(){clearInterval(tm);tm=setInterval(function(){go(i+1)},6500)}
s.querySelector(".prev").onclick=function(){go(i-1);auto()};s.querySelector(".next").onclick=function(){go(i+1);auto()};
d.forEach(function(b,j){b.onclick=function(){go(j);auto()}});
var x0=null;t.addEventListener("touchstart",function(e){x0=e.touches[0].clientX},{passive:true});t.addEventListener("touchend",function(e){if(x0==null)return;var dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40){go(i+(dx<0?1:-1));auto()}x0=null});
s.addEventListener("mouseenter",function(){clearInterval(tm)});s.addEventListener("mouseleave",auto);auto()})();</script>"""

# ---------- REVIEWS ----------
def reviews():
    rv = sorted([b for b in BOOKS if b.get("fbText")], key=lambda b: (b.get("end") or "0"), reverse=True)
    nb = sum(1 for b in rv if b.get("lang") == "bn")
    cards = []
    for b in rv:
        sc = f'<div class="score">{b["rating"]}<small>/100</small></div>' if b.get("rating") else ""
        fb = f'<a href="{e(b["fbUrl"])}" target="_blank" rel="noopener">Original post on Facebook</a>' if b.get("fbUrl") else ""
        fin = ("finished " + d(b["end"])) if b.get("end") else ""
        cv = tile(b, "tile", False).replace("<a ", "<span ").replace("</a>", "</span>")
        cards.append(f'<article class="rv" id="{b["id"]}" data-l="{b.get("lang")}"><a class="rvc" href="/book/{b["id"]}/">{cv}</a>'
                     f'<div class="rvb"><div class="rvh"><div><h2><a href="/book/{b["id"]}/">{e(b["title"])}</a></h2><p class="au">{e(b.get("author"))}</p><p class="mono">{fin}</p></div>{sc}</div>'
                     f'<div class="rvt clamp">{paras(b["fbText"])}</div><div class="rva"><button class="more">Read full review ↓</button>{(f'<a href="{dossier(b)[0]}" download>Download the book dossier (PDF)</a>') if dossier(b) else ""}{fb}</div></div></article>')
    body = (f'<section class="lhead"><h1>Reviews <small>পাঠ প্রতিক্রিয়া</small></h1><p>{len(rv)} reviews written after finishing — {nb} in Bengali, {len(rv)-nb} in English. Newest first.</p></section>'
            f'<section class="filters"><div class="chips" data-k="lang"><button data-v="" class="on">All · {len(rv)}</button><button data-v="bn">বাংলা · {nb}</button><button data-v="en">English · {len(rv)-nb}</button></div></section>'
            f'<section class="rvs">{"".join(cards)}</section>')
    page("/reviews/", "Reviews — ধূসর পাণ্ডুলিপি", f"{len(rv)} book reviews in Bengali and English.", body, active="/reviews/", script=RVJS)
RVJS = """<script>(function(){document.querySelectorAll(".rv").forEach(function(r){var t=r.querySelector(".rvt"),b=r.querySelector(".more");if(t.scrollHeight<=t.clientHeight+8){t.classList.remove("clamp");b.remove();return}b.onclick=function(){var o=t.classList.toggle("clamp");b.textContent=o?"Read full review ↓":"Show less ↑";if(o)r.scrollIntoView({block:"start"})}});
if(location.hash){var h=document.getElementById(location.hash.slice(1));if(h){var t=h.querySelector(".rvt.clamp"),b=h.querySelector(".more");if(t){t.classList.remove("clamp");b.textContent="Show less ↑"}}}
var c=document.querySelector(".chips");c.addEventListener("click",function(e){var x=e.target.closest("button");if(!x)return;c.querySelectorAll("button").forEach(function(y){y.classList.toggle("on",y===x)});var v=x.dataset.v;document.querySelectorAll(".rv").forEach(function(r){r.style.display=!v||r.dataset.l===v?"":"none"})})})();</script>"""

# ---------- TIMELINE ----------
ARX = re.compile(r"(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?,?\s+(\d{4})")
def arrival(b):
    sm = b.get("summary") or ""
    if not re.search(r"Bought|Arrived|Received|Got|Delivered|gift|Added", sm, re.I): return None
    m = list(ARX.finditer(sm))
    if not m: return None
    m = m[-1]; return DT.date(int(m.group(3)), MON.index(m.group(2)) + 1, int(m.group(1)))
def timeline():
    ev = []  # (sortkey, precision, kind, html, book)
    QREF = {}
    def add(dt, prec, kind, text, b=None): ev.append((dt, prec, kind, text, b))
    for b in BOOKS:
        t = f'<a href="/book/{b["id"]}/">{e(b["title"])}</a>'; au = e(b.get("author") or "")
        if b.get("end"):
            p = pd(b["end"]); prec = 3 if p[2] else 2 if p[1] else 1
            dt = DT.date(p[0], p[1] or 12, p[2] or 28)
            sc = f' · <b class="tsc">{b["rating"]}/100</b>' if b.get("rating") else ""
            rv = f' · <a href="/reviews/#{b["id"]}">review</a>' if b.get("fbText") else ""
            add(dt, prec, "fin", f"Finished {t} <span>— {au}</span>{sc}{rv}", b)
        if b.get("start"):
            p = pd(b["start"]);
            if p and p[2]: add(DT.date(*p), 3, "start", f"Started {t} <span>— {au}</span>", b)
        a = arrival(b)
        if a: add(a, 3, "arr", f"{t} arrived <span>— {au}</span>" + (" · a gift" if "gift" in (b.get("summary") or "").lower() else ""), b)
        pl = sorted(b.get("plog") or [], key=lambda x: x["d"])
        of = (b.get("progress") or {}).get("of")
        for i, x in enumerate(pl):
            if x.get("p") and i:
                prev = pl[i-1]["p"]; n = x["p"] - prev
                pct = f' ({round(x["p"]*100/of)}%)' if of else ""
                add(DT.date.fromisoformat(x["d"]), 3, "prog", f"Read {t} to p. {x['p']}{pct} <span>· {n} pages that day</span>" if n > 0 else f"{t}: p. {x['p']}", b)
        qd = collections.Counter(q.get("date")[:10] for q in b.get("quotes") or [] if q.get("date"))
        for dd, n in qd.items():
            try: add(DT.date.fromisoformat(dd), 3, "quote", f"Kept {n} quote{'s' if n>1 else ''} from {t}", None); QREF[len(ev) - 1] = b
            except Exception: pass
    cat = sorted(b.get("createdAt", "")[:10] for b in BOOKS if b.get("createdAt"))
    if cat: add(DT.date.fromisoformat(cat[0]), 3, "mile", f"Began this catalogue — the home library starts being recorded, book by book")
    add(DT.date(2026, 12, 28), 3, "mile", "dhusarpandulipi.in goes live")
    # order within one day, earliest first; a book started that day gets its pages/quotes after the start
    rank = {"arr": 0, "prog": 1, "quote": 2, "fin": 3, "start": 4, "mile": 7}
    for i, qb in QREF.items(): ev[i] = ev[i] + (qb,)
    def r(x):
        k, b = x[2], (x[5] if len(x) > 5 else x[4])
        if k in ("prog", "quote") and b and (b.get("start") or "")[:10] == str(x[0])[:10]:
            return 5 if k == "prog" else 6
        return rank[k]
    ev.sort(key=lambda x: (x[0], r(x)), reverse=True)
    ev = [x[:5] for x in ev]
    # group by month (year-only events grouped by year)
    groups = collections.OrderedDict()
    for dt, prec, kind, text, b in ev:
        key = (dt.year, dt.month if prec >= 2 else 0)
        groups.setdefault(key, []).append((dt, prec, kind, text, b))
    LBL = {"fin": "Finished", "start": "Started", "arr": "Arrived", "prog": "Reading", "quote": "Quotes", "mile": "Milestone"}
    yrs = sorted({k[0] for k in groups}, reverse=True)
    h = [f'<section class="lhead"><h1>Reading timeline <small>সময়রেখা</small></h1><p>Everything the journal knows, newest first: books started and finished, pages read, quotes kept and books arriving. Older entries have only a month or a year, because they were recorded later from memory and old posts.</p></section>',
         '<nav class="pnav">' + "".join(f'<a href="#y{y}">{y}</a>' for y in yrs) + '</nav><section class="tl">']
    seen = set()
    for (y, m), items in groups.items():
        anchor = f' id="y{y}"' if y not in seen else ""; seen.add(y)
        lab = f"{['','January','February','March','April','May','June','July','August','September','October','November','December'][m]} {y}" if m else str(y)
        nfin = sum(1 for i in items if i[2] == "fin")
        h.append(f'<div class="tlm"{anchor}><h2>{lab}</h2>{f"<span class=mono>{nfin} finished</span>" if nfin else ""}</div><ol>')
        # collapse many arrivals on one day
        bucket = collections.OrderedDict()
        for it in items: bucket.setdefault((it[0], it[1], it[2] if it[2] == "arr" else id(it)), []).append(it)
        for (dt, prec, _), its in bucket.items():
            kind = its[0][2]
            day = f"{dt.day} {MON[dt.month-1]}" if prec == 3 else ("during the month" if prec == 2 else "during the year")
            if kind == "arr" and len(its) > 1:
                covers = "".join(tile(i[4], "tile mini2", False) for i in its)
                text = f"{len(its)} books arrived<div class='tlcov'>{covers}</div>"
                thumb = ""
            else:
                text = its[0][3]; b = its[0][4]
                thumb = tile(b, "tile mini2", False) if (b and kind in ("fin", "arr", "start")) else ""
            h.append(f'<li class="k-{kind}"><span class="dot"></span><div class="tld">{day}</div><div class="tlb"><span class="tag">{LBL[kind]}</span><div class="tlt">{text}</div></div>{thumb}</li>')
        h.append("</ol>")
    h.append("</section>")
    page("/timeline/", "Reading timeline — ধূসর পাণ্ডুলিপি", "A diary of books started, finished and arriving.", "".join(h), active="/timeline/")

# ---------- STATS ----------
def pd(s):
    s = str(s or "")
    m = re.match(r"(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", s)
    return (int(m.group(1)), int(m.group(2) or 0), int(m.group(3) or 0)) if m else None
def stats():
    fin = read; yr = TODAY.year
    rated = [b for b in fin if b.get("rating")]
    avg = round(sum(b["rating"] for b in rated) / len(rated)) if rated else 0
    hof = sum(1 for b in rated if b["rating"] >= 90)
    def dur(b):
        a, z = pd(b.get("start")), pd(b.get("end"))
        if not a or not z or not a[2] or not z[2]: return None
        return (DT.date(*z) - DT.date(*a)).days + 1
    durs = sorted(x for x in map(dur, fin) if x)
    med = durs[(len(durs) - 1) // 2] if durs else None
    nq = sum(len(b.get("quotes") or []) for b in BOOKS); nw = sum(len(b.get("words") or []) for b in BOOKS)
    finY = [b for b in fin if (pd(b.get("end")) or (0,))[0] == yr]
    h = [f'<section class="lhead"><h1>Statistics <small>পরিসংখ্যান</small></h1><p class="mut">Hover or tap any bar or cover for details.</p></section>']
    h.append('<section class="nums">' + "".join(f'<div><b>{v}</b><span>{k}</span><small>{sub}</small></div>' for v, k, sub in [
        (len(fin), "books read", f"{len(finY)} finished in {yr}"), (f"{avg}<em>/100</em>", "average score", f"{hof} in the hall of fame (90+)"),
        (f"{med if med else '—'}<em> days</em>", "a book usually takes", f"median of {len(durs)} dated reads"), (nq, "quotes kept", f"{nw} words learned")]) + "</section>")
    # year by year
    ys = collections.Counter((pd(b.get("end")) or (None,))[0] for b in fin); ys.pop(None, None)
    y0 = min(ys); arr = [(y, ys.get(y, 0)) for y in range(y0, yr + 1)]; mx = max(c for _, c in arr)
    def vb(items):  # (label, count, tip, hot)
        m = max(1, max(c for _, c, _, _ in items))
        return '<div class="vb">' + "".join(f'<div class="c" title="{e(tip)}"><span class="n">{c or ""}</span><div class="bar{" hot" if hot else ""}{" z" if not c else ""}" style="height:{max(4, c/m*140) if c else 2}px"></div><span class="x">{lab}</span></div>' for lab, c, tip, hot in items) + "</div>"
    every = 2 if len(arr) > 10 else 1
    h.append('<section class="sgrid"><div class="scard w12"><h2>Books finished, year by year</h2><p class="mut">Years with a finish date recorded</p>' + vb([(y if (yr - y) % every == 0 else "", c, f"{y}: {c} finished", y == yr) for y, c in arr]) + "</div>")
    # year in covers
    months = [[] for _ in range(12)]
    for b in finY:
        p = pd(b.get("end"))
        if p and p[1]: months[p[1]-1].append(b)
    h.append(f'<div class="scard w12"><h2>{yr} in covers</h2><p class="mut">{len(finY)} books, each placed in the month it was finished</p><div class="yc">' + "".join(
        f'<div class="mc"><div class="m">' + "".join(tile(b, "tile mini") for b in bs) + f'</div><div class="ml">{MON[i]}</div></div>' for i, bs in enumerate(months)) + "</div></div>")
    # scores
    bins = [(sc, [b for b in rated if sc <= b["rating"] < sc + 5 or (sc == 95 and b["rating"] >= 95)]) for sc in range(60, 100, 5)]
    h.append('<div class="scard w8"><h2>How I score</h2><p class="mut">Rated books in 5-point bands · red is 90 and above</p>' + vb([(sc, len(bs), f"{sc}–{sc+4 if sc<95 else 100}: " + ", ".join(f'{b["title"]} {b["rating"]}' for b in sorted(bs, key=lambda b: -b["rating"])[:5]), sc >= 90) for sc, bs in bins]) + "</div>")
    # shelf ring
    own = [b for b in BOOKS if b.get("owned")]; ownread = sum(1 for b in own if b.get("status") == "finished"); unread = sum(1 for b in own if b.get("status") == "shelf")
    pct = round(ownread * 100 / len(own)) if own else 0
    C = 2 * 3.14159 * 52
    h.append(f'<div class="scard w4"><h2>The shelf</h2><p class="mut">How much of what I own I\'ve read</p><div class="ring"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" class="rb"/><circle cx="60" cy="60" r="52" class="rf" stroke-dasharray="{C*pct/100:.1f} {C:.1f}" transform="rotate(-90 60 60)"/><text x="60" y="66" text-anchor="middle">{pct}%</text></svg><div class="facts"><p><b>{len(own)}</b> owned</p><p><b>{ownread}</b> read</p><p><b>{unread}</b> waiting</p></div></div></div>')
    # languages / kinds
    lang = collections.Counter(b.get("lang") for b in BOOKS); gen = collections.Counter(b.get("genre") or "other" for b in BOOKS)
    def hb(items):
        m = max(c for _, c in items)
        return '<div class="hb">' + "".join(f'<div class="r"><span class="l">{e(l)}</span><div class="b"><i style="width:{c*100/m:.0f}%"></i></div><span class="n">{c}</span></div>' for l, c in items) + "</div>"
    h.append('<div class="scard w6"><h2>Languages &amp; kinds</h2>' + hb([("বাংলা · Bengali", lang.get("bn", 0)), ("English", lang.get("en", 0)), ("Fiction", gen.get("fiction", 0)), ("Non-fiction", gen.get("nonfiction", 0))]) + "</div>")
    h.append('<div class="scard w6"><h2>Where the authors are from</h2>' + hb([(CN.get(c, c), n) for c, n in countries.most_common(8)]) + '<p class="mut"><a href="/map/">See the map</a></p></div>')
    # arrivals by month (last 12 months)
    arr2 = collections.Counter(acq(b).strftime("%Y-%m") for b in own)
    ms = []; y, m = TODAY.year, TODAY.month
    for _ in range(12): ms.append((y, m)); m -= 1; y, m = (y - 1, 12) if m == 0 else (y, m)
    ms.reverse()
    h.append('<div class="scard w12"><h2>Added to the library, month by month</h2><p class="mut">The catalogue began in October 2026, so that month holds the backlog</p>' + vb([(MON[m-1], arr2.get(f"{y}-{m:02d}", 0), f"{MON[m-1]} {y}: {arr2.get(f'{y}-{m:02d}',0)} books", (y, m) == (TODAY.year, TODAY.month)) for y, m in ms]) + "</div>")
    # top rated
    top = sorted(rated, key=lambda b: -b["rating"])[:10]
    h.append('<div class="scard w12"><h2>Hall of fame <small>সেরা</small></h2><div class="fin">' + "".join(f'<a class="frow" href="/book/{b["id"]}/">{tile(b,"tile sm",False).replace("<a ","<span ").replace("</a>","</span>")}<span class="ft"><b>{e(b["title"])}</b><i>{e(b.get("author"))}</i></span><span class="score">{b["rating"]}<small>/100</small></span></a>' for b in top) + "</div></div></section>")
    page("/stats/", "Statistics — ধূসর পাণ্ডুলিপি", f"{len(fin)} books read, average score {avg}, {len(BOOKS)} in the library.", "".join(h), active="/stats/", script=TIPJS)

TIPJS = """<div id="tip"></div><script>(function(){var t=document.getElementById("tip");document.querySelectorAll("[title]").forEach(function(el){var s=el.getAttribute("title");if(!s)return;el.removeAttribute("title");el.dataset.tip=s;
function show(ev){t.textContent=s;t.style.display="block";var x=Math.min(ev.clientX+12,innerWidth-t.offsetWidth-8);t.style.left=Math.max(8,x)+"px";t.style.top=(ev.clientY-40)+"px"}
el.addEventListener("mousemove",show);el.addEventListener("mouseleave",function(){t.style.display="none"});el.addEventListener("click",function(ev){if(el.tagName!=="A"){show(ev);ev.stopPropagation()}})});document.addEventListener("click",function(){t.style.display="none"})})();</script>"""

# ---------- LIBRARY ----------
GROUP_RE = re.compile(r"\((anthology|eds?\.?|intro\.?|সংকলন|সম্পাদিত|সম্পাদনা)\)|&|,|·|সম্পাদনা", re.I)
AUTHOR_ALIAS = {"Fyodor Dostoyevsky": "Fyodor Dostoevsky", "সৈয়দ ওয়ালীউল্লাহ্": "সৈয়দ ওয়ালীউল্লাহ"}
HONOR_RE = re.compile(r"^(ড\.\s*|ডাঃ\s*|ডা\.\s*|শ্রী|Dr\.?\s+)")
def author_key(b):
    """(group name, sort key). Anthologies and multi-author books go to one shared group."""
    a = (b.get("author") or "").strip()
    a = AUTHOR_ALIAS.get(a, a)
    if not a or GROUP_RE.search(a):
        return ("", "")
    if b.get("lang") == "bn":
        return (a, HONOR_RE.sub("", a))
    w = HONOR_RE.sub("", a).split()
    return (a, (w[-1] + " " + " ".join(w[:-1])).lower())

def library():
    tiles = []
    for b in sorted(BOOKS, key=acq, reverse=True):
        a = acq(b); g, k = author_key(b)
        attrs = (f'data-s="{b.get("status")}" data-l="{b.get("lang")}" data-g="{b.get("genre") or ""}" data-a="{a.isoformat()}" '
                 f'data-r="{b.get("rating") or 0}" data-t="{e(b["title"])}" data-af="{e(g)}" data-ak="{e(k)}" '
                 f'data-q="{e((b["title"]+" "+(b.get("author") or "")).lower())}" '
                 f'data-x="{e(blurb(b) or excerpt(b.get("fbText") or b.get("summary") or "", 420))}" data-xk="{"review" if b.get("fbText") else ("blurb" if blurb(b) else ("notes" if b.get("summary") else ""))}" data-au="{e(b.get("author") or "")}"')
        tiles.append(tile(b).replace('<a class="tile"', f'<a class="tile" {attrs}', 1))
    c = collections.Counter(b.get("status") for b in BOOKS)
    body = f'''<section class="lhead"><h1>The library <small>গ্রন্থাগার</small></h1><p class="mut"><span id="cnt">{len(BOOKS)}</span> books</p></section>
<section class="filters"><input id="q" type="search" placeholder="Search title or author · বই বা লেখক খুঁজুন">
<div class="chips" data-k="status"><button data-v="" class="on">All</button><button data-v="finished">Read · {c["finished"]}</button><button data-v="reading">Reading</button><button data-v="shelf">On the shelf · {c["shelf"]}</button></div>
<div class="chips" data-k="lang"><button data-v="" class="on">Both languages</button><button data-v="en">English</button><button data-v="bn">বাংলা</button></div>
<div class="chips" data-k="genre"><button data-v="" class="on">All kinds</button><button data-v="fiction">Fiction</button><button data-v="nonfiction">Non-fiction</button></div>
<div class="chips" data-k="sort"><span class="clab">Arrange by</span><button data-v="author" class="on">Author</button><button data-v="title">Title</button><button data-v="recent">Newest arrivals</button><button data-v="score">Score</button></div></section>
<nav class="lj" id="lj"></nav>
<div id="lib"></div>
<div class="sheet" id="sheet" hidden><div class="sbk"></div><div class="sbox" role="dialog" aria-modal="true" aria-labelledby="sht"><button class="shx" aria-label="Close">×</button><div class="sin"></div></div></div>
<div hidden id="pool">{"".join(tiles)}</div>'''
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
    h = [f'''<article class="book"><div class="bcov">{f'<img src="{c}" alt="Cover of {e(b["title"])}">' if c else f'<div class="ph big"><b>{e(b["title"])}</b><i>{e(b.get("author"))}</i></div>'}{STAMP if b.get("status") in ("finished","reading") else ""}</div>
<div class="bmeta"><div class="eyebrow st-{st}">{en} · {bn}</div><h1>{e(b["title"])}</h1><p class="au">{e(b.get("author"))}</p><p class="mut">{" · ".join(meta)}</p>
{f'<div class="bigscore"><b>{b["rating"]}</b><span>/100</span></div>' if b.get("rating") else ""}<p class="mono">{" · ".join(dates)}</p>''']
    if st == "reading" and b.get("progress"):
        p = b["progress"]; h.append(f'{pbar(p.get("pct",0))}<p class="mono">Page {p.get("page")} of {p.get("of")} · {p.get("pct")}% · {d(p.get("date"))}</p>')
    if blurb(b):
        h.append(f'<p class="blurb">{e(blurb(b))}</p>')
    if copy_photo(b):
        h.append(f'<figure class="ourcopy"><a href="{copy_photo(b)}" target="_blank" rel="noopener"><img src="{copy_photo(b)}" alt="Title page of our copy, stamped and dated" loading="lazy"></a><figcaption>Our copy — dated and stamped on the title page</figcaption></figure>')
    h.append("</div></article>")
    if b.get("fbText"):
        h.append(f'<section class="review{" bn" if b.get("lang")=="bn" else ""}"><h2>Review <small>পাঠ প্রতিক্রিয়া</small> <a class="allrv" href="/reviews/">All reviews</a></h2>{paras(b["fbText"])}{f"<p><a class=btn href={e(b["fbUrl"])} rel=noopener target=_blank>Read the original post on Facebook</a></p>" if b.get("fbUrl") else ""}</section>')
        ds = dossier(b)
        if ds:
            h.append(f'<section id="dossier" class="doss"><a href="{ds[0]}" class="dth" download><img src="{ds[1]}" alt="First page of the {e(b["title"])} dossier" loading="lazy"></a><div><h2>The book dossier</h2><p>A printable keepsake: the review, the people of the book, the reading journey day by day, trivia, lines kept and where to go next. {ds[2]} A4 pages, black and white, signed.</p><p><a class="btn" href="{ds[0]}" download>Download the dossier (PDF)</a> <a class="lnk" href="{ds[0]}" target="_blank" rel="noopener">Open in browser</a></p></div></section>')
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
CAUD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "canon_audio.json")))
def caud(i):
    a = CAUD.get(i["t"] + "|" + i["a"])
    if not a: return "", ""
    n = f'{a["n"]/1000:.1f}k'.replace(".0k", "k") if a["n"] >= 1000 else str(a["n"])
    lab = "Great audiobook" if a["tier"] == "A" else "Good audiobook"
    return (f' ga ga{a["tier"]}', f'<a class="aud" href="https://www.audible.in/pd/{a["asin"]}" target="_blank" rel="noopener" title="Open on Audible India"><span class="al">{lab}</span>{e(a["narr"])} · {a["h"]} h · ★ {a["perf"]:.1f} narration ({n} ratings)</a>')

def canon():
    ci = canon_index(); h = ['<section class="lhead"><h1>The Canon <small>তালিকা</small></h1><p>A long list of novels worth owning, built period by period: for 2000–2026, the strongest English-language novel of each year and its runner-up; then ten landmarks in translation; then twenty for each earlier twenty-year span, and the essential classics before 1900. Supernatural and fantasy are left out by choice; Bengali books are deliberately not ranked here. Covers mark the ones already on the shelf.</p></section>']
    h.append('<nav class="pnav">' + "".join(f'<a href="#{p["id"]}">{e(p["n"])}</a>' for p in CANON) + "</nav>")
    na = sum(1 for p in CANON for i in p["items"] if caud(i)[0])
    h.append(f'<div class="chips audf" data-k="aud"><button data-v="" class="on">All books</button><button data-v="ga">Good audiobook on Audible India · {na}</button><button data-v="gaA">Great narration only</button></div>')
    for p in CANON:
        items = p["items"]; have = [i for i in items if ci.get(key(i["t"]))]
        h.append(f'<section id="{p["id"]}" class="period"><div class="sh"><h2>{e(p["n"])} <small>{e(p["s"])}</small></h2><span class="mono">{len(have)} / {len(items)} on the shelf</span></div>{pbar(round(len(have)*100/len(items)))}<div class="cgrid">')
        for i in items:
            b = ci.get(key(i["t"]))
            role = f'<span class="role">{e(i["y"])}{" · "+e(i["r"]) if i.get("r") else ""}</span>'
            if b:
                st = b.get("status"); lab = {"finished": "Read", "reading": "Reading"}.get(st, "On the shelf")
                gc, ga = caud(i)
                h.append(f'<div class="cc own{gc}"><a href="/book/{b["id"]}/">{tile(b,"tile",False).replace("<a ","<span ").replace("</a>","</span>")}<span class="cb {st}">{lab}</span>{role}<b>{e(i["t"])}</b><i>{e(i["a"])} · {e(CN.get(i["c"], i["c"]))}</i></a>{ga}</div>')
            else:
                art = f'<div class="ccv"><img loading="lazy" src="/canon-covers/{i["cv"]}.jpg" alt="Cover of {e(i["t"])}"><span class="ny">Not yet on the shelf</span></div>' if i.get("cv") else f'<div class="cph" style="--h:{sum(map(ord,i["t"]))%360}"><b>{e(i["t"])}</b><i>{e(i["a"])}</i><small>{e(i["y"])}</small></div>'
                gc, ga = caud(i)
                h.append(f'<div class="cc miss{gc}" tabindex="0">{art}{role}<b>{e(i["t"])}</b><i>{e(i["a"])} · {e(CN.get(i["c"], i["c"]))}{" · "+e(i["l"]) if i.get("l") and i.get("l")!="English" else ""}</i><p class="why">{e(i.get("w"))}</p>{ga}</div>')
        h.append("</div></section>")
    h.append("""<script>(function(){var c=document.querySelector('.audf');if(!c)return;c.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;c.querySelectorAll('button').forEach(function(x){x.classList.toggle('on',x===b)});var v=b.dataset.v;document.querySelectorAll('.cc').forEach(function(x){x.style.display=!v||x.classList.contains(v)?'':'none'});document.querySelectorAll('.period').forEach(function(p){var any=[].some.call(p.querySelectorAll('.cc'),function(x){return x.style.display!=='none'});p.style.display=any?'':'none'})})})();</script>""")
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
    open(f"{ROOT}/favicon.svg", "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#2C3B6B"/><g transform="translate(9 7) scale(.82)"><path d="M50 8 L74 36 L66 70 H34 L26 36 Z" fill="#ECEAE5"/><path d="M50 8 V52" stroke="#2C3B6B" stroke-width="3"/><circle cx="50" cy="54" r="5" fill="#2C3B6B"/><rect x="30" y="74" width="40" height="8" rx="2" fill="#E68C80"/><rect x="30" y="85" width="40" height="7" rx="2" fill="#9A948A"/></g></svg>')
    open(f"{ROOT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    urls = ["/", "/library/", "/canon/", "/map/", "/stats/", "/reviews/", "/timeline/"] + [f"/book/{b['id']}/" for b in BOOKS]
    open(f"{ROOT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>")

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/assets", exist_ok=True)
    shutil.rmtree(f"{ROOT}/book", ignore_errors=True)
    open(f"{ROOT}/assets/site.css", "w").write(CSS)
    shutil.copy(os.path.join(os.path.dirname(__file__), "lib.js"), f"{ROOT}/assets/lib.js")
    for f in ("stamp.webp", "stamp-light.webp"): shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), f"{ROOT}/assets/{f}")
    _pwa = os.path.join(os.path.dirname(__file__), "pwa")
    for f in os.listdir(_pwa):
        if f.endswith(".png"): shutil.copy(f"{_pwa}/{f}", f"{ROOT}/{f}")
    open(f"{ROOT}/sw.js", "w").write(open(f"{_pwa}/sw.js").read().replace("__VER__", VER))
    json.dump({"name": "ধূসর পাণ্ডুলিপি", "short_name": "ধূসর পাণ্ডুলিপি", "description": "The reading journal and home library of Soumya Mukherjee.",
               "id": "/", "start_url": "/", "scope": "/", "display": "standalone", "orientation": "portrait",
               "background_color": "#E4E3DE", "theme_color": "#2C3B6B", "lang": "en",
               "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                         {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                         {"src": "/icon-mask-192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
                         {"src": "/icon-mask-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
               "shortcuts": [{"name": "Reviews", "url": "/reviews/"}, {"name": "Library", "url": "/library/"}, {"name": "Timeline", "url": "/timeline/"}]},
              open(f"{ROOT}/manifest.webmanifest", "w"), ensure_ascii=False, indent=1)
    page("/offline/", "Offline — ধূসর পাণ্ডুলিপি", "You are offline.", '<section class="lhead"><h1>You are offline <small>সংযোগ নেই</small></h1><p>This page has not been saved on this phone yet. Pages you have opened before still work without the internet. <a href="/">Go to the home page</a>.</p></section>')
    home(); library(); canon(); mappage(); stats(); reviews(); timeline(); nowpage(); misc()
    for b in BOOKS: book(b)
    print("pages:", len(BOOKS) + 5)
