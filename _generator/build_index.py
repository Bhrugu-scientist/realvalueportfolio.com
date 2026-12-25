#!/usr/bin/env python3
"""
Rebuilds blog.html from the articles in blog/ (one source of truth: the
articles themselves). Run after any article is added, merged or removed.
generate.py calls this after every publish.
"""
import datetime
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOG = ROOT / "blog"
OUT = ROOT / "blog.html"
SITE = "https://realvalueportfolio.com"
WA = ("https://api.whatsapp.com/send?phone=919662019850&text="
      "Hi%2C+I+read+the+Real+Value+blog+and+I%27d+like+a+free+portfolio+review.")

# Pages that were merged into another article (kept as redirects, not listed).
MERGED = {
    "never-stop-sip-in-a-crash": "never-stop-sip-market-fall",
    "step-up-sip-why-it-matters": "step-up-top-up-sip",
    "tds-on-mutual-funds-for-nris": "nri-mutual-fund-taxation-and-tds",
    "growth-vs-dividend-idcw-option": "tax-on-dividend-idcw-option",
}

# Most-searched articles (Search Console), shown first.
FEATURED = [
    "what-is-a-sip-and-how-does-it-actually-work",
    "fd-vs-mutual-fund",
    "sip-amount-for-comfortable-retirement",
]

# (id, label, one-line intro, rule). First matching rule wins.
CATS = [
    ("nri", "NRI Investing", "Investing in India from abroad: KYC, tax, TDS, repatriation.",
     lambda s: "nri" in s or s.startswith("nre-") or s in {"sip-from-abroad-how-it-works"}),
    ("tax", "Tax", "What you actually pay, and the legal ways to pay less.",
     lambda s: re.search(r"tax|ltcg|indexation|itr|capital-gains|fifo|tds", s)),
    ("retire", "Retirement & FIRE", "Corpus maths, monthly income, and retiring on your terms.",
     lambda s: re.search(r"fire|retire|swp|annuity|monthly-income|run-out|sabbatical", s)),
    ("behaviour", "Investor Behaviour", "Where most returns are really lost: in our own reactions.",
     lambda s: re.search(r"panic|never-stop|crash|all-time-high|recency|boring|underperform-their|stopping|rebalance|redeem", s)),
    ("wealth", "Family Wealth & Gujarat", "For business families, HNIs and big life goals.",
     lambda s: re.search(r"hni|wealth|crore|estate|legacy|nomination|liquidity|stocks-to-managed|business-owner|gujarat|bharuch|real-value|child|marriage|sukanya|married", s)),
    ("compare", "Comparisons", "X vs Y, answered with numbers, not opinions.",
     lambda s: "-vs-" in s),
    ("funds", "Choosing Funds", "How to judge a fund before you put money in it.",
     lambda s: re.search(r"smallcap|sortino|best-|check-if|factsheet|expense|star-rating|alpha|capture|rolling|underperformance|nfo|international|sectoral|3-fund|direct-vs", s)),
    ("basics", "SIP & Basics", "Start here. The ideas everything else is built on.",
     lambda s: True),
]

# Category order on the page (basics first for new readers).
ORDER = ["basics", "compare", "funds", "tax", "retire", "behaviour", "wealth", "nri"]

MONTHS = "January February March April May June July August September October November December".split()


def grab(pat, text, default=""):
    m = re.search(pat, text, re.S)
    return html.unescape(m.group(1).strip()) if m else default


def load():
    arts = []
    for f in sorted(BLOG.glob("*.html")):
        slug = f.stem
        if slug in MERGED:
            continue
        t = f.read_text(encoding="utf-8")
        title = grab(r"<h1[^>]*>(.*?)</h1>", t) or grab(r"<title>(.*?)\s*\|", t)
        title = re.sub(r"<[^>]+>", "", title)
        desc = grab(r'property="og:description" content="([^"]*)"', t) or \
            grab(r'name="description" content="([^"]*)"', t)
        desc = re.split(r"\s*(By Real Value|AMFI-registered MFD)", desc)[0].rstrip(" .") + "."
        date = grab(r'"datePublished":"([0-9-]{10})', t, "2026-01-01")
        mins = grab(r"(\d+) min read", t)
        if not mins:
            words = len(re.sub(r"<[^>]+>", " ", t).split())
            mins = str(max(3, round(words / 220)))
        cat = next(c[0] for c in CATS if c[3](slug))
        arts.append(dict(slug=slug, title=title, desc=desc, date=date, mins=int(mins), cat=cat))
    return arts


def fmt_date(d):
    y, m, _ = d.split("-")
    return f"{MONTHS[int(m) - 1][:3]} {y}"


def card(a, cls="card"):
    label = next(c[1] for c in CATS if c[0] == a["cat"])
    e = html.escape
    return (f'<a class="{cls}" href="/blog/{a["slug"]}.html" data-cat="{a["cat"]}" '
            f'data-q="{e((a["title"] + " " + a["desc"]).lower())}">'
            f'<span class="k">{e(label)}</span>'
            f'<h3>{e(a["title"])}</h3><p>{e(a["desc"])}</p>'
            f'<span class="m">{a["mins"]} min read · {fmt_date(a["date"])}</span></a>')


def build():
    import links
    links.run()   # repair dead links, add "Read next" blocks
    arts = load()
    by = {a["slug"]: a for a in arts}
    feat = [by[s] for s in FEATURED if s in by]
    newest = sorted(arts, key=lambda a: a["date"], reverse=True)[:6]

    chips = ['<button class="chip on" data-f="all">All</button>']
    sections = []
    for cid in ORDER:
        c = next(x for x in CATS if x[0] == cid)
        items = sorted([a for a in arts if a["cat"] == cid], key=lambda a: a["date"], reverse=True)
        if not items:
            continue
        chips.append(f'<button class="chip" data-f="{cid}">{html.escape(c[1])} <i>{len(items)}</i></button>')
        sections.append(
            f'<section class="sec" id="{cid}" data-sec="{cid}"><div class="sh">'
            f'<h2>{html.escape(c[1])}</h2><p>{html.escape(c[2])}</p></div>'
            f'<div class="grid">{"".join(card(a) for a in items)}</div></section>')

    ld = {
        "@context": "https://schema.org", "@type": "Blog",
        "name": "The Real Value Blog",
        "description": "Mutual fund, SIP, tax and wealth guides for Indian and Gujarati investors, from Real Value, Bharuch.",
        "url": f"{SITE}/blog.html",
        "publisher": {"@type": "Organization", "name": "Real Value Portfolio Management & Marketing", "url": SITE},
        "blogPost": [{"@type": "BlogPosting", "headline": a["title"], "url": f'{SITE}/blog/{a["slug"]}.html',
                      "datePublished": a["date"]} for a in newest],
    }

    page = TEMPLATE
    rep = {
        "{{LD}}": json.dumps(ld, ensure_ascii=False),
        "{{COUNT}}": str(len(arts)),
        "{{CHIPS}}": "".join(chips),
        "{{FEATURED}}": card(feat[0], "card big") + "".join(card(a) for a in feat[1:]) if feat else "",
        "{{NEWEST}}": "".join(card(a, "card row") for a in newest),
        "{{SECTIONS}}": "".join(sections),
        "{{WA}}": WA,
        "{{YEAR}}": str(datetime.date.today().year),
    }
    for k, v in rep.items():
        page = page.replace(k, v)
    OUT.write_text(page, encoding="utf-8")
    write_redirects()
    return len(arts)


def write_redirects():
    """Merged articles become permanent redirects (meta refresh + canonical)."""
    for old, new in MERGED.items():
        url = f"{SITE}/blog/{new}.html"
        (BLOG / f"{old}.html").write_text(
            f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>'
            f'<title>Moved</title><link rel="canonical" href="{url}"/>'
            f'<meta name="robots" content="noindex, follow"/>'
            f'<meta http-equiv="refresh" content="0; url=/blog/{new}.html"/></head>'
            f'<body><p>This guide has moved: <a href="/blog/{new}.html">read it here</a>.</p></body></html>',
            encoding="utf-8")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<link rel="icon" href="/favicon.ico" sizes="any"/>
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"/>
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"/>
<link rel="manifest" href="/site.webmanifest"/>
<meta name="theme-color" content="#232323"/>
<title>Mutual Fund, SIP & Tax Guides | The Real Value Blog, Gujarat</title>
<meta name="description" content="{{COUNT}} plain-language guides on SIPs, mutual funds, tax, retirement and NRI investing, from Real Value: Bharuch's mutual fund distributor since 1994. ARN 24454."/>
<meta name="robots" content="index, follow, max-image-preview:large"/>
<link rel="canonical" href="https://realvalueportfolio.com/blog.html"/>
<meta property="og:title" content="The Real Value Blog: money, explained properly"/>
<meta property="og:description" content="Plain-language guides on SIPs, mutual funds, tax and retirement, from Bharuch, Gujarat."/>
<meta property="og:type" content="website"/>
<meta property="og:url" content="https://realvalueportfolio.com/blog.html"/>
<script type="application/ld+json">{{LD}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<style>
:root{--bg:#FCFCFC;--ink:#232323;--muted:#6b6b6b;--soft:#9a9a9a;--line:#e9e9e9;--card:#ffffff;--green:#1a6645;--tint:#f2f7f4;--blue:#4A7EFF;}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);font-family:"DM Sans",sans-serif;line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:inherit}
/* nav: same pill as the homepage */
#nw{position:sticky;top:0;z-index:50;padding:14px 4%}
#nav{max-width:1180px;margin:0 auto;display:flex;align-items:center;gap:20px;background:#232323;color:#fff;border-radius:999px;padding:9px 10px 9px 14px;box-shadow:0 8px 30px rgba(0,0,0,.14)}
.nl{display:flex;align-items:center;gap:10px;text-decoration:none}
.lm{width:30px;height:30px;border-radius:8px;background:var(--green);display:grid;place-items:center;font-weight:700;font-size:14px}
.lt{font-weight:600;font-size:15px}.lt em{font-style:normal;font-weight:400;opacity:.6}
.nlinks{display:flex;gap:22px;list-style:none;margin-left:auto;font-size:14px}
.nlinks a{text-decoration:none;opacity:.72}.nlinks a:hover,.nlinks a.on{opacity:1}
.bgc{background:var(--blue);color:#fff;text-decoration:none;font-weight:600;font-size:14px;padding:9px 18px;border-radius:999px;white-space:nowrap}
/* hero */
.hero{max-width:1180px;margin:0 auto;padding:72px 4% 40px}
.eb{font-size:12px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:var(--green)}
.hero h1{font-size:clamp(40px,6.4vw,84px);line-height:1.02;letter-spacing:-.035em;font-weight:600;margin:18px 0 22px;max-width:980px}
.hero h1 .s{font-family:"Instrument Serif",serif;font-style:italic;font-weight:400;letter-spacing:-.01em;color:var(--green)}
.hero .lead{font-size:19px;color:var(--muted);max-width:640px}
.proof{display:flex;flex-wrap:wrap;gap:0;margin-top:40px;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.proof div{flex:1 1 160px;padding:20px 22px 20px 0}
.proof b{display:block;font-size:28px;font-weight:600;letter-spacing:-.02em}
.proof span{font-size:13px;color:var(--muted)}
/* tools */
.tools{position:sticky;top:76px;z-index:40;background:rgba(252,252,252,.92);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.ti{max-width:1180px;margin:0 auto;padding:14px 4%;display:flex;gap:14px;align-items:center}
.srch{flex:0 0 260px;display:flex;align-items:center;gap:8px;border:1px solid var(--line);background:#fff;border-radius:999px;padding:9px 14px}
.srch input{border:0;outline:0;font:inherit;font-size:14px;width:100%;background:none}
.chips{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}.chips::-webkit-scrollbar{display:none}
.chip{font:inherit;font-size:13.5px;font-weight:500;white-space:nowrap;border:1px solid var(--line);background:#fff;color:var(--ink);padding:8px 14px;border-radius:999px;cursor:pointer}
.chip i{font-style:normal;color:var(--soft);margin-left:3px}
.chip.on{background:var(--ink);color:#fff;border-color:var(--ink)}.chip.on i{color:rgba(255,255,255,.55)}
/* content */
main{max-width:1180px;margin:0 auto;padding:0 4% 40px}
.sh{display:flex;justify-content:space-between;align-items:baseline;gap:20px;margin:64px 0 22px;padding-bottom:14px;border-bottom:1px solid var(--ink)}
.sh h2{font-size:30px;font-weight:600;letter-spacing:-.02em}
.sh p{color:var(--muted);font-size:15px;text-align:right;max-width:420px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.feat{grid-template-columns:1.4fr 1fr;grid-template-rows:1fr 1fr}
.card{display:flex;flex-direction:column;gap:10px;text-decoration:none;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:24px;transition:transform .18s,box-shadow .18s,border-color .18s}
.card:hover{transform:translateY(-3px);border-color:#d6d6d6;box-shadow:0 14px 34px rgba(0,0,0,.07)}
.card .k{font-size:11.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--green)}
.card h3{font-size:19px;line-height:1.28;font-weight:600;letter-spacing:-.01em}
.card p{font-size:14.5px;color:var(--muted);flex:1}
.card .m{font-size:12.5px;color:var(--soft)}
.card.big{grid-row:1/3;background:var(--ink);color:#fff;border-color:var(--ink);padding:36px;justify-content:flex-end;min-height:380px}
.card.big h3{font-size:clamp(26px,3vw,38px);letter-spacing:-.025em}
.card.big p{color:rgba(255,255,255,.66);flex:0;font-size:16px}
.card.big .k{color:#8fd1ad}.card.big .m{color:rgba(255,255,255,.45)}
.newest{display:grid;grid-template-columns:repeat(2,1fr);gap:0 36px}
.card.row{border:0;border-bottom:1px solid var(--line);border-radius:0;padding:18px 0;background:none;gap:6px}
.card.row:hover{transform:none;box-shadow:none}.card.row:hover h3{color:var(--green)}
.card.row p{display:none}
.hidden{display:none!important}
.empty{display:none;padding:60px 0;color:var(--muted);text-align:center}
/* cta + footer */
.cta{max-width:1180px;margin:72px auto 0;padding:0 4%}
.ci{background:var(--ink);color:#fff;border-radius:26px;padding:52px;display:flex;justify-content:space-between;align-items:center;gap:30px;flex-wrap:wrap}
.ci h2{font-size:clamp(26px,3.4vw,40px);letter-spacing:-.025em;font-weight:600;max-width:620px;line-height:1.12}
.ci h2 .s{font-family:"Instrument Serif",serif;font-style:italic;font-weight:400;color:#8fd1ad}
.ci p{color:rgba(255,255,255,.6);margin-top:10px}
.ci a{background:var(--blue);color:#fff;text-decoration:none;font-weight:600;padding:15px 28px;border-radius:999px;white-space:nowrap}
footer{max-width:1180px;margin:0 auto;padding:44px 4% 60px;font-size:12.5px;color:var(--muted);line-height:1.7}
footer b{color:var(--ink)}
@media(max-width:900px){.nlinks{display:none}#nav{justify-content:space-between}.grid{grid-template-columns:1fr 1fr}.feat{grid-template-columns:1fr;grid-template-rows:auto}.card.big{grid-row:auto;min-height:300px}.ti{flex-direction:column;align-items:stretch}.srch{flex:auto}.sh{flex-direction:column;gap:6px}.sh p{text-align:left}}
@media(max-width:600px){.hero{padding:44px 16px 28px}main,.ti,.cta,footer{padding-left:16px;padding-right:16px}#nw{padding:10px 12px}.grid,.newest{grid-template-columns:1fr}.ci{padding:32px 24px}.proof div{flex:1 1 45%}.tools{top:68px}.bgc{padding:8px 14px}}
</style>
</head>
<body>
<div id="nw"><nav id="nav" aria-label="Main navigation">
  <a href="/" class="nl" aria-label="Real Value Home"><div class="lm">R</div><span class="lt">Real <em>Value</em></span></a>
  <ul class="nlinks">
    <li><a href="/">Home</a></li><li><a href="/calculator.html">Calculator</a></li>
    <li><a href="/markets.html">Markets</a></li><li><a href="/blog.html" class="on">Blog</a></li><li><a href="/team.html">Team</a></li>
  </ul>
  <a class="bgc" href="{{WA}}" target="_blank" rel="noopener">Free Review</a>
</nav></div>

<header class="hero">
  <div class="eb">The Real Value Blog</div>
  <h1>Gujarat's money questions, <span class="s">answered properly.</span></h1>
  <p class="lead">Plain-language guides on SIPs, mutual funds, tax and retirement. Written in Bharuch by the family that has been doing this since 1994.</p>
  <div class="proof">
    <div><b>Since 1994</b><span>Mutual funds, Bharuch</span></div>
    <div><b>₹100Cr+</b><span>Invested through us, held with NJ India</span></div>
    <div><b>1,000+</b><span>Investors</span></div>
    <div><b>{{COUNT}}</b><span>Guides, free</span></div>
  </div>
</header>

<div class="tools"><div class="ti">
  <label class="srch"><svg width="15" height="15" fill="none" stroke="#9a9a9a" stroke-width="2" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg><input id="q" type="search" placeholder="Search {{COUNT}} guides" aria-label="Search guides"/></label>
  <div class="chips" role="tablist">{{CHIPS}}</div>
</div></div>

<main>
  <section class="sec" data-sec="top" id="top-reads">
    <div class="sh"><h2>Most read</h2><p>What Gujarat is searching for right now.</p></div>
    <div class="grid feat">{{FEATURED}}</div>
  </section>
  <section class="sec" data-sec="top">
    <div class="sh"><h2>Latest</h2><p>Fresh from the desk.</p></div>
    <div class="newest">{{NEWEST}}</div>
  </section>
  {{SECTIONS}}
  <p class="empty" id="empty">Nothing matches that yet. Ask us on WhatsApp and we'll write it.</p>
</main>

<div class="cta"><div class="ci">
  <div><h2>Want this worked out for <span class="s">your</span> money?</h2><p>Free portfolio review. No obligation, no pressure.</p></div>
  <a href="{{WA}}" target="_blank" rel="noopener">Chat on WhatsApp</a>
</div></div>

<footer>
  <p><b>Real Value Portfolio Management &amp; Marketing</b> · AMFI-registered Mutual Fund Distributor · ARN 24454 · Bharuch, Gujarat</p>
  <p>Mutual fund investments are subject to market risks, read all scheme related documents carefully. Articles are educational and not personal investment advice. Past performance is not indicative of future returns. As a distributor we earn commission from fund houses on regular plans; this is disclosed upfront.</p>
  <p>© {{YEAR}} Real Value</p>
</footer>

<script>
(function(){
  var q=document.getElementById('q'),chips=[].slice.call(document.querySelectorAll('.chip')),
      secs=[].slice.call(document.querySelectorAll('.sec')),empty=document.getElementById('empty'),f='all';
  function run(){
    var t=(q.value||'').trim().toLowerCase(),any=false,filtering=t||f!=='all';
    secs.forEach(function(s){
      var top=s.getAttribute('data-sec')==='top';
      if(top){s.classList.toggle('hidden',!!filtering);return;}
      var shown=0;
      [].slice.call(s.querySelectorAll('.card')).forEach(function(c){
        var ok=(f==='all'||c.getAttribute('data-cat')===f)&&(!t||c.getAttribute('data-q').indexOf(t)>-1);
        c.classList.toggle('hidden',!ok);if(ok)shown++;
      });
      s.classList.toggle('hidden',!shown);if(shown)any=true;
    });
    empty.style.display=any?'none':'block';
  }
  chips.forEach(function(c){c.addEventListener('click',function(){
    chips.forEach(function(x){x.classList.remove('on')});c.classList.add('on');f=c.getAttribute('data-f');run();
    try{history.replaceState(null,'',f==='all'?location.pathname:'#'+f)}catch(e){}
    window.scrollTo({top:document.querySelector('.tools').offsetTop-70,behavior:'smooth'});
  })});
  q.addEventListener('input',run);
  var h=location.hash.slice(1);
  if(h){var c=document.querySelector('.chip[data-f="'+h+'"]');if(c)c.click();}
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    n = build()
    print(f"blog.html rebuilt: {n} articles")
