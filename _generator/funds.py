#!/usr/bin/env python3
"""
Builds /mutual-funds/: one page per fund (direct vs regular returns, SIP XIRR, calendar years,
worst fall, rolling 3-year returns, category rank, peers), one page per category, one per AMC,
and a hub with search. Data: _generator/.cache/funds.json from funds_data.py.
Writes sitemap-funds.xml. Re-run any time; idempotent.
"""
import json, html, re, datetime as dt, statistics as st
from pathlib import Path
from funds_data import CAT, CATS, slugify, build, CACHE

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "mutual-funds"
SITE = "https://realvalueportfolio.com"
WA = "https://api.whatsapp.com/send?phone=919662019850&text="
DISC = ("Mutual fund investments are subject to market risks. Read all scheme related documents carefully. "
        "Past performance does not guarantee future returns. Returns are computed from daily NAVs published by AMFI; "
        "periods over one year are annualised (CAGR), SIP returns are XIRR of ₹10,000 invested on the same date each month. "
        "This page is information, not a recommendation to buy or sell any scheme. "
        "Real Value — AMFI Registered Mutual Fund Distributor, ARN 24454.")

CAT_INFO = {
    "flexi-cap": "invest at least 65% in equity and can move freely between large, mid and small companies.",
    "large-cap": "invest at least 80% in India's 100 largest listed companies.",
    "mid-cap": "invest at least 65% in companies ranked 101 to 250 by market value.",
    "small-cap": "invest at least 65% in companies ranked below 250 by market value. They swing the most.",
    "large-and-mid-cap": "invest at least 35% each in large companies (top 100) and mid-sized companies (101 to 250).",
    "multi-cap": "must hold at least 25% each in large, mid and small companies.",
    "elss-tax-saver": "are equity funds with a 3-year lock-in. Under the old tax regime, up to ₹1.5 lakh a year counts for Section 80C.",
    "focused": "hold at most 30 stocks, so a few big calls drive results.",
    "value": "buy companies that look cheap against their earnings or assets.",
    "contra": "take positions against the current market mood.",
    "dividend-yield": "invest mainly in companies that pay high dividends.",
    "sectoral-thematic": "bet on one sector or theme, such as banks, technology, pharma or manufacturing.",
    "aggressive-hybrid": "keep 65% to 80% in equity and the rest in debt.",
    "balanced-advantage": "move between equity and debt based on market valuations, within a model the fund house sets.",
    "multi-asset-allocation": "hold at least three asset classes, such as equity, debt and gold, with at least 10% in each.",
    "arbitrage": "earn the price gap between the cash and futures market. Taxed like equity, returns close to liquid funds.",
    "equity-savings": "mix equity, arbitrage and debt for lower swings than a pure equity fund.",
    "conservative-hybrid": "keep 75% to 90% in debt and 10% to 25% in equity.",
    "balanced-hybrid": "keep 40% to 60% each in equity and debt.",
    "overnight": "lend for one day at a time. The lowest-risk debt category.",
    "liquid": "invest in debt and money market papers maturing within 91 days. Used for parking money.",
    "money-market": "invest in money market instruments maturing within one year.",
    "ultra-short-duration": "hold debt with a portfolio duration of 3 to 6 months.",
    "low-duration": "hold debt with a portfolio duration of 6 to 12 months.",
    "short-duration": "hold debt with a portfolio duration of 1 to 3 years.",
    "medium-duration": "hold debt with a portfolio duration of 3 to 4 years.",
    "medium-to-long-duration": "hold debt with a portfolio duration of 4 to 7 years.",
    "long-duration": "hold debt with a portfolio duration above 7 years. Most sensitive to interest rates.",
    "dynamic-bond": "can change their portfolio duration freely as interest rates move.",
    "corporate-bond": "invest at least 80% in the highest-rated (AA+ and above) company bonds.",
    "banking-and-psu": "invest at least 80% in bonds of banks, public sector companies and public financial institutions.",
    "credit-risk": "invest at least 65% in bonds rated below AA+, for higher interest with higher default risk.",
    "gilt": "invest at least 80% in government securities. No default risk, but prices move with interest rates.",
    "gilt-10y": "hold government securities with a portfolio duration of about 10 years.",
    "floater": "invest at least 65% in floating-rate bonds.",
    "index-equity": "copy a stock market index such as the Nifty 50, at a low cost.",
    "index-debt": "copy a bond index, often a target-maturity index.",
    "index-hybrid": "copy an index that mixes equity and debt.",
    "fof-overseas": "invest in funds or ETFs abroad, giving exposure to foreign markets.",
    "fof-domestic": "invest in other Indian mutual funds or ETFs.",
    "retirement": "are solution-oriented funds with a 5-year lock-in or until retirement age.",
    "childrens": "are solution-oriented funds with a 5-year lock-in or until the child turns 18.",
    "life-cycle": "shift from equity to debt as the target year approaches.",
}

def esc(s): return html.escape(str(s), quote=True)
def pct(x, d=1): return "–" if x is None else f"{x*100:.{d}f}%"
def inr(x):
    x = round(x)
    if abs(x) >= 1e7: return f"₹{x/1e7:.2f} crore"
    if abs(x) >= 1e5: return f"₹{x/1e5:.2f} lakh"
    return "₹" + f"{x:,}"
def nice_date(s): return dt.date.fromisoformat(s).strftime("%-d %b %Y")
def mon_year(s): return dt.date.fromisoformat(s).strftime("%b %Y")
def short_amc(a): return a.replace(" Mutual Fund", "")
def plan(f): return f.get("D") or f.get("R")
def catname(c): return CAT[c][1]
def catplural(c): return catname(c).replace("Fund", "Funds") if catname(c).endswith("Fund") else catname(c) + "s"
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))

CSS = """
.wrap{max-width:860px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:0 0 28px}
.kpis div{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px}
.kpis small{display:block;color:var(--muted);font-size:13px}.kpis b{font-size:22px}
.tbl td.n,.tbl th.n{text-align:right;white-space:nowrap}
.pos{color:#1a6645}.neg{color:#b3261e}
.chart{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px;margin:0 0 28px}
.chart svg{width:100%;height:auto;display:block}
.legend{font-size:13px;color:var(--muted);margin-top:6px}.legend i{display:inline-block;width:14px;height:3px;vertical-align:middle;margin:0 6px 0 12px}
.note{font-size:14px;color:var(--muted)}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px;margin:0 0 28px}
.grid2 a{display:block;border:1px solid var(--line);border-radius:10px;padding:12px 14px;text-decoration:none;color:var(--ink);background:#fff;font-size:15px}
.grid2 a b{color:var(--green)}.grid2 a span{display:block;color:var(--muted);font-size:13px}
#q{width:100%;font:inherit;font-size:17px;padding:12px 14px;border:1px solid var(--line);border-radius:10px;margin:0 0 12px}
#res a{display:block;padding:8px 0;border-bottom:1px solid var(--line);text-decoration:none;color:var(--ink)}
#res a span{color:var(--muted);font-size:13px;margin-left:8px}
.cas{border:1px solid #d6e7dd;background:#f4f9f6;border-radius:12px;padding:18px 20px;margin:0 0 28px}
@media (max-width:600px){h1{font-size:30px}}
"""

def head(title, desc, url, schemas, robots="index, follow, max-image-preview:large"):
    s = "\n".join(f'<script type="application/ld+json">{J(x)}</script>' for x in schemas)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<link rel="icon" href="/favicon.ico" sizes="any"/>
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"/>
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"/>
<meta name="theme-color" content="#1a6645"/>
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}"/>
<meta name="robots" content="{robots}"/>
<link rel="canonical" href="{url}"/>
<meta property="og:type" content="website"/>
<meta property="og:title" content="{esc(title)}"/>
<meta property="og:description" content="{esc(desc)}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{SITE}/photos/og-home.png"/>
<meta name="twitter:card" content="summary_large_image"/>
{s}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/blog/article.css">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
"""

def foot(asof):
    return f"""  <div class="disc">{DISC} NAV data as of {nice_date(asof)}.</div>
</div>
<script src="/rv-site.js" defer></script>
</body>
</html>
"""

def crumbs(items):
    nav = " › ".join(f'<a href="{u}">{esc(n)}</a>' if u else esc(n) for n, u in items)
    sch = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (u or "")} for i, (n, u) in enumerate(items) if u or i == len(items) - 1]}
    return f'  <nav class="bc">{nav}</nav>\n', sch

def faq_block(qas):
    sch = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in qas]}
    h = "  <h2>Frequently asked questions</h2>\n" + "\n".join(f"  <h3>{esc(q)}</h3>\n  <p>{a}</p>" for q, a in qas)
    return h, sch

def cta(text, label, head="Already hold this fund, or deciding between a few?"):
    msg = WA + re.sub(" ", "+", text).replace("&", "%26")
    return f"""  <div class="cta">
    <div style="font-size:20px;font-weight:700;">{head}</div>
    <div style="opacity:.8;margin-top:6px;">Free portfolio review on WhatsApp, for investors anywhere in India and NRIs abroad.</div>
    <a data-rv="{label}" target="_blank" rel="noopener" href="{msg}">Chat on WhatsApp</a>
  </div>
"""

def cls(x): return "" if x is None else ("pos" if x >= 0 else "neg")
def td(x): return f'<td class="n {cls(x)}">{pct(x)}</td>'

def chart(f):
    lines = [(p, f[p]["g5"]) for p in "DR" if p in f]
    if not lines: return ""
    W, H, pl, pb = 760, 260, 60, 28
    allv = [v for _, s in lines for _, v in s]; lo, hi = min(allv), max(allv)
    lo = min(lo, 10000); pad = (hi - lo) * .08 or 1; lo -= pad; hi += pad
    n = len(lines[0][1]) - 1
    X = lambda i: pl + (W - pl - 10) * i / n
    Y = lambda v: 10 + (H - pb - 10) * (1 - (v - lo) / (hi - lo))
    o = []
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        o.append(f'<line x1="{pl}" x2="{W-10}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#eee"/><text x="{pl-6}" y="{Y(v)+4:.1f}" font-size="11" text-anchor="end" fill="#888">{inr(round(v, -2))}</text>')
    s0 = lines[0][1]
    for i, anc in ((0, "start"), (n // 2, "middle"), (n, "end")):
        o.append(f'<text x="{X(i):.1f}" y="{H-8}" font-size="11" text-anchor="{anc}" fill="#888">{mon_year(s0[i][0])}</text>')
    col = {"D": "#1a6645", "R": "#9a9a9a"}
    for p, s in lines:
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, (_, v) in enumerate(s))
        o.append(f'<polyline fill="none" stroke="{col[p]}" stroke-width="2.5" points="{pts}"/>')
    leg = "".join(f'<i style="background:{col[p]}"></i>{"Direct" if p=="D" else "Regular"}: {inr(s[-1][1])}' for p, s in lines)
    yrs = round((dt.date.fromisoformat(s0[-1][0]) - dt.date.fromisoformat(s0[0][0])).days / 365.25, 1)
    return (f'  <h2>What ₹10,000 became</h2>\n  <div class="chart"><svg viewBox="0 0 {W} {H}" role="img" aria-label="Growth of ₹10,000 over {yrs} years">{"".join(o)}</svg>'
            f'<div class="legend">₹10,000 invested {nice_date(s0[0][0])}{leg}</div></div>\n')

# ------------------------------------------------------------------ fund page
def rank_in(f, funds_by_cat, key):
    vals = [(plan(x).get(key), x["slug"]) for x in funds_by_cat[f["cat"]] if plan(x).get(key) is not None]
    vals.sort(reverse=True)
    for i, (_, s) in enumerate(vals, 1):
        if s == f["slug"]: return i, len(vals)
    return None, len(vals)

def cat_avg(funds_by_cat, cat, key, p="D"):
    v = [x[p][key] for x in funds_by_cat[cat] if p in x and x[p].get(key) is not None]
    return st.median(v) if len(v) >= 3 else None

def fund_page(f, funds_by_cat, asof):
    P = plan(f); D, R = f.get("D"), f.get("R")
    name, cat = f["name"], f["cat"]
    url = f"{SITE}/mutual-funds/{f['slug']}.html"
    rk = "r5" if P.get("r5") is not None else ("r3" if P.get("r3") is not None else "r1")
    yrs = {"r5": 5, "r3": 3, "r1": 1}[rk]
    rank, of = rank_in(f, funds_by_cat, rk)
    sipk = "sip5" if P.get("sip5") else ("sip3" if P.get("sip3") else None)
    # answer
    parts = []
    if D and D.get(rk) is not None:
        s = f"{name} returned {pct(D[rk])} a year over the last {yrs} year{'s' if yrs > 1 else ''} in the direct plan"
        if R and R.get(rk) is not None: s += f" and {pct(R[rk])} in the regular plan"
        parts.append(s + f", to {nice_date(P['date'])}.")
    elif R and R.get(rk) is not None:
        parts.append(f"{name} (regular plan) returned {pct(R[rk])} a year over the last {yrs} year{'s' if yrs > 1 else ''}, to {nice_date(P['date'])}.")
    if sipk:
        sp = P[sipk]; n = int(sipk[-1])
        parts.append(f"A ₹10,000 monthly SIP for {n} years ({inr(sp['invested'])} invested) would be worth {inr(sp['value'])} today, an XIRR of {pct(sp['xirr'])}.")
    if rank: parts.append(f"That ranks #{rank} of {of} {catplural(cat).lower()} on {yrs}-year returns.")
    answer = " ".join(parts) or f"{name} is a {catname(cat).lower()} from {f['amc']}."
    title = f"{name}: Returns, NAV & SIP Returns ({mon_year(P['date'])})"
    desc = re.sub(r"\s+", " ", answer)[:158]
    # kpis
    k = [("NAV" + (" (direct)" if D else ""), f"₹{P['nav']:,.2f}"), (f"{yrs}-year return", pct(P.get(rk)))]
    if sipk: k.append((f"{sipk[-1]}-year SIP XIRR", pct(P[sipk]["xirr"])))
    if P.get("dd"): k.append(("Worst fall", pct(P["dd"]["fall"])))
    kp = "".join(f"<div><small>{a}</small><b>{b}</b></div>" for a, b in k)
    # returns table
    rows = []
    for y in (1, 3, 5, 10):
        key = f"r{y}"
        if not any(x and x.get(key) is not None for x in (D, R)): continue
        rows.append(f"<tr><td>{y} year{'s' if y>1 else ''}</td>{td(D.get(key) if D else None)}{td(R.get(key) if R else None)}{td(cat_avg(funds_by_cat, cat, key))}</tr>")
    rows.append(f"<tr><td>Since launch</td>{td(D.get('si') if D else None)}{td(R.get('si') if R else None)}<td class=\"n\">–</td></tr>")
    rt = ('  <h2>Returns</h2>\n  <table class="tbl"><tr><th>Period</th><th class="n">Direct</th><th class="n">Regular</th>'
          f'<th class="n">{esc(catname(cat))} median</th></tr>{"".join(rows)}</table>\n'
          '  <p class="note">Periods over one year are annualised. Category median is the middle direct-plan return among funds with that much history.</p>\n')
    # SIP
    srows = []
    for key, n in (("sip3", 3), ("sip5", 5)):
        for p, x in (("Direct", D), ("Regular", R)):
            if x and x.get(key):
                s = x[key]; srows.append(f"<tr><td>{n} years · {p}</td><td class=\"n\">{inr(s['invested'])}</td><td class=\"n\">{inr(s['value'])}</td>{td(s['xirr'])}</tr>")
    sipt = ("  <h2>SIP returns</h2>\n  <p>₹10,000 invested every month, on the same date, ending today.</p>\n"
            '  <table class="tbl"><tr><th>SIP</th><th class="n">Invested</th><th class="n">Value now</th><th class="n">XIRR</th></tr>'
            + "".join(srows) + "</table>\n") if srows else ""
    # calendar
    cal = P.get("cal") or {}
    years = sorted(cal)[-8:]
    calt = ""
    if years:
        cmed = {}
        for y in years:
            v = [x["D"]["cal"][y] for x in funds_by_cat[cat] if "D" in x and x["D"]["cal"].get(y) is not None]
            cmed[y] = st.median(v) if len(v) >= 3 else None
        calt = ("  <h2>Year by year</h2>\n  <table class=\"tbl\"><tr><th>Year</th>" + "".join(f'<th class="n">{y}{" (so far)" if y == int(P["date"][:4]) else ""}</th>' for y in years) + "</tr>"
                f"<tr><td>{'Direct' if D else 'Regular'}</td>" + "".join(td(cal[y]) for y in years) + "</tr>"
                "<tr><td>Category median</td>" + "".join(td(cmed[y]) for y in years) + "</tr></table>\n")
    # risk
    risk = ""
    dd, r3 = P.get("dd"), P.get("roll3")
    if dd or r3:
        risk = "  <h2>How bad did it get?</h2>\n"
        if dd:
            rec = f"It took until {nice_date(dd['recovered'])} to get back to the old high." if dd["recovered"] else "It has not yet recovered to that high."
            risk += f"  <p>The worst fall since launch was <strong>{pct(dd['fall'])}</strong>, from {nice_date(dd['peak'])} to {nice_date(dd['trough'])}. {rec}</p>\n"
        if r3:
            risk += (f"  <p>Across {r3['n']} three-year holding periods since launch (one starting each month), returns ranged from "
                     f"<strong>{pct(r3['min'])}</strong> to <strong>{pct(r3['max'])}</strong> a year, with a middle value of {pct(r3['med'])}. "
                     + ("None of them lost money." if r3["neg"] == 0 else f"{r3['neg']*100:.0f}% of them lost money.") + "</p>\n")
    # direct vs regular
    dvr = ""
    if D and R and D.get(rk) is not None and R.get(rk) is not None:
        gap = D[rk] - R[rk]
        dvr = (f"  <h2>Direct or regular plan?</h2>\n  <p>Both plans hold the same portfolio. Over {yrs} year{'s' if yrs>1 else ''} the regular plan returned "
               f"{gap*100:.2f} percentage points a year less, because its expense ratio includes the distributor's commission. "
               "With a regular plan you get a distributor who handles paperwork, rebalancing and reviews; with direct you do it yourself. "
               "Real Value is an AMFI-registered distributor and is paid through regular plans.</p>\n")
    # peers
    peers = sorted([x for x in funds_by_cat[cat] if x is not f and plan(x).get(rk) is not None], key=lambda x: -plan(x)[rk])[:8]
    pt = ""
    if peers:
        pt = (f"  <h2>Other {esc(catplural(cat).lower())}</h2>\n  <table class=\"tbl\"><tr><th>Fund</th><th class=\"n\">1 year</th><th class=\"n\">3 years</th><th class=\"n\">5 years</th></tr>"
              + "".join(f'<tr><td><a href="/mutual-funds/{x["slug"]}.html">{esc(x["name"])}</a></td>{td(plan(x).get("r1"))}{td(plan(x).get("r3"))}{td(plan(x).get("r5"))}</tr>' for x in peers)
              + f'</table>\n  <p><a href="/mutual-funds/category/{cat}.html">All {esc(catplural(cat).lower())} ranked →</a></p>\n')
    # faq
    qas = [(f"What is the NAV of {name} today?",
            f"The direct growth NAV was ₹{D['nav']:,.4f} on {nice_date(D['date'])}" + (f" and the regular growth NAV ₹{R['nav']:,.4f}." if R else ".") if D else f"The regular growth NAV was ₹{R['nav']:,.4f} on {nice_date(R['date'])}.")]
    if P.get(rk) is not None:
        qas.append((f"What is the {yrs}-year return of {name}?", f"{pct(P[rk])} a year (CAGR) in the {'direct' if D else 'regular'} plan, to {nice_date(P['date'])}." + (f" It ranks #{rank} of {of} in its category on this measure." if rank else "")))
    if sipk:
        sp = P[sipk]
        qas.append((f"What would a ₹10,000 SIP in {name} be worth?", f"₹10,000 a month for {sipk[-1]} years, {inr(sp['invested'])} in total, would be worth {inr(sp['value'])} today, an XIRR of {pct(sp['xirr'])}."))
    qas.append((f"What type of fund is {name}?", f"It is a {catname(cat).lower()} from {f['amc']}. {catplural(cat)} {CAT_INFO.get(cat, '')}".strip()))
    if D and R:
        qas.append((f"Which is better, {name} direct or regular?", "Same portfolio, same fund manager. The direct plan costs less and so returns a little more; the regular plan pays a distributor who gives you service and advice. Pick based on whether you want that help."))
    faqh, faqs = faq_block(qas)
    nav, bcs = crumbs([("Real Value", "/"), ("Mutual funds", "/mutual-funds/"), (catplural(cat), f"/mutual-funds/category/{cat}.html"), (name, None)])
    bcs["itemListElement"][-1]["item"] = url
    prod = {"@context": "https://schema.org", "@type": "FinancialProduct", "name": name, "url": url, "category": catname(cat),
            "provider": {"@type": "Organization", "name": f["amc"]}, "description": desc}
    cas = ('  <div class="cas"><strong>Hold this and other funds?</strong> Upload your CAS to see your real return, overlap and costs across every fund you own. '
           'It runs in your browser; your statement is never uploaded. <a href="/tools/cas-analyser.html" data-rv="fund_cas">Analyse my portfolio →</a></div>\n')
    body = (nav + f"  <h1>{esc(name)}</h1>\n  <div class=\"meta\">{esc(catname(cat))} · {esc(f['amc'])} · data to {nice_date(P['date'])}</div>\n"
            f"  <div class=\"answer\"><strong>Short answer:</strong> {answer}</div>\n  <div class=\"kpis\">{kp}</div>\n"
            + rt + chart(f) + sipt + calt + risk + dvr + cas + cta(f"Hi, I was looking at {name} on your website and want a free portfolio review.", "fund_bottom")
            + pt + faqh + "\n")
    return head(title, desc, url, [prod, faqs, bcs]) + body + foot(asof)

# ------------------------------------------------------------------ category page
def ranked_table(funds, rk="r5"):
    funds = sorted(funds, key=lambda x: (plan(x).get(rk) is None, -(plan(x).get(rk) or 0), -(plan(x).get("r3") or -9)))
    rows = []
    for i, x in enumerate(funds, 1):
        P = plan(x); s5 = (P.get("sip5") or {}).get("xirr")
        rows.append(f'<tr><td>{i}</td><td><a href="/mutual-funds/{x["slug"]}.html">{esc(x["name"])}</a></td>{td(P.get("r1"))}{td(P.get("r3"))}{td(P.get("r5"))}{td(s5)}</tr>')
    return ('<table class="tbl"><tr><th>#</th><th>Fund</th><th class="n">1 year</th><th class="n">3 years</th><th class="n">5 years</th><th class="n">5-year SIP</th></tr>'
            + "".join(rows) + "</table>\n")

def cat_page(cat, funds, asof):
    url = f"{SITE}/mutual-funds/category/{cat}.html"
    n = len(funds); cp = catplural(cat)
    top = sorted([x for x in funds if plan(x).get("r5") is not None], key=lambda x: -plan(x)["r5"])[:3]
    med5 = st.median([plan(x)["r5"] for x in funds if plan(x).get("r5") is not None] or [0])
    ans = f"There are {n} {cp.lower()} in India with at least a year of NAV history. {cp} {CAT_INFO.get(cat, '')}"
    if top:
        ans += (f" Over the last 5 years the highest returns came from {', '.join(esc(x['name']) for x in top)} "
                f"({', '.join(pct(plan(x)['r5']) for x in top)} a year); the category median was {pct(med5)}.")
    title = f"Best {cp} in India: All {n} Ranked by Returns ({mon_year(asof)})"
    desc = re.sub("<[^>]+>", "", ans)[:158]
    nav, bcs = crumbs([("Real Value", "/"), ("Mutual funds", "/mutual-funds/"), (cp, None)])
    bcs["itemListElement"][-1]["item"] = url
    lst = {"@context": "https://schema.org", "@type": "ItemList", "name": title, "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/mutual-funds/{x['slug']}.html", "name": x["name"]}
        for i, x in enumerate(sorted(funds, key=lambda x: -(plan(x).get("r5") or -9))[:50])]}
    qas = [(f"Which is the best {catname(cat).lower()}?",
            "No fund is best for everyone. The table ranks funds by past 5-year returns, which do not guarantee future returns. "
            "Also look at how far each fell in bad years, its consistency over rolling periods, its cost, and how it fits the rest of your portfolio."),
           (f"What is a {catname(cat).lower()}?", f"{cp} {CAT_INFO.get(cat, '')}")]
    faqh, faqs = faq_block(qas)
    body = (nav + f"  <h1>{esc(cp)}: All {n} Ranked by Returns</h1>\n  <div class=\"meta\">Direct growth plans (regular where no direct plan exists) · data to {nice_date(asof)}</div>\n"
            f"  <div class=\"answer\"><strong>Short answer:</strong> {ans}</div>\n"
            + ranked_table(funds) + '  <p class="note">Sorted by 5-year return; funds younger than 5 years are listed after, by 3-year return. Returns over one year are annualised. Click a fund for SIP returns, worst fall and year-by-year returns.</p>\n'
            + cta(f"Hi, I'm comparing {cp.lower()} on your website and want help choosing.", "category_bottom", "Not sure which of these fits you?") + faqh + "\n")
    return head(title, desc, url, [lst, faqs, bcs]) + body + foot(asof)

def amc_page(amc, funds, asof):
    slug = slugify(amc); url = f"{SITE}/mutual-funds/amc/{slug}.html"
    title = f"{amc}: All {len(funds)} Schemes, Returns & NAV ({mon_year(asof)})"
    desc = f"Every open-ended {amc} scheme with 1, 3 and 5-year returns, SIP returns and NAV, grouped by category. Data from AMFI to {nice_date(asof)}."
    nav, bcs = crumbs([("Real Value", "/"), ("Mutual funds", "/mutual-funds/"), (amc, None)])
    bcs["itemListElement"][-1]["item"] = url
    body = nav + f"  <h1>{esc(amc)}: All Schemes and Returns</h1>\n  <div class=\"meta\">{len(funds)} open-ended schemes · data to {nice_date(asof)}</div>\n"
    for slug_c, cname, grp, _ in CATS:
        fs = [x for x in funds if x["cat"] == slug_c]
        if fs: body += f'  <h2><a href="/mutual-funds/category/{slug_c}.html" style="color:inherit">{esc(catplural(slug_c))}</a></h2>\n' + ranked_table(fs)
    body += cta(f"Hi, I hold {amc} funds and want a free portfolio review.", "amc_bottom", "Hold funds from this fund house?")
    return head(title, desc, url, [bcs]) + body + foot(asof)

def hub(funds, cats, amcs, asof):
    url = f"{SITE}/mutual-funds/"
    title = f"Mutual Fund Returns in India: {len(funds):,} Funds Compared ({mon_year(asof)})"
    desc = f"Returns, SIP returns, NAV and worst falls for {len(funds):,} Indian mutual funds, ranked within each category. Free, updated weekly from AMFI data."
    nav, bcs = crumbs([("Real Value", "/"), ("Mutual funds", None)])
    bcs["itemListElement"][-1]["item"] = url
    body = nav + f"""  <h1>Mutual Fund Returns, Compared</h1>
  <div class="answer"><strong>Every open-ended fund in India, in one place.</strong> {len(funds):,} funds with direct and regular returns, SIP returns, year-by-year results and their worst falls, ranked within each category. Updated weekly from AMFI NAV data.</div>
  <input id="q" type="search" placeholder="Search a fund, e.g. Parag Parikh Flexi Cap" autocomplete="off">
  <div id="res"></div>
  <div class="cas"><strong>Want to see your own portfolio?</strong> Upload your CAS (consolidated account statement) for your real returns, category mix and overlaps. It runs in your browser. <a href="/tools/cas-analyser.html" data-rv="hub_cas">Analyse my portfolio →</a></div>
"""
    for grp in ("Equity", "Hybrid", "Debt", "Index", "Solution", "Other"):
        cs = [c for c in CATS if c[2] == grp and c[0] in cats]
        if not cs: continue
        body += f"  <h2>{grp} funds</h2>\n  <div class=\"grid2\">" + "".join(
            f'<a href="/mutual-funds/category/{c[0]}.html"><b>{esc(catplural(c[0]))}</b><span>{len(cats[c[0]])} funds</span></a>' for c in cs) + "</div>\n"
    body += "  <h2>By fund house</h2>\n  <div class=\"grid2\">" + "".join(
        f'<a href="/mutual-funds/amc/{slugify(a)}.html"><b>{esc(short_amc(a))}</b><span>{len(fs)} funds</span></a>' for a, fs in sorted(amcs.items())) + "</div>\n"
    idx = [[x["name"], x["slug"], short_amc(x["amc"])] for x in funds]
    body += f"""<script>
const F={J(idx)};
const q=document.getElementById('q'),res=document.getElementById('res');
q.addEventListener('input',()=>{{const t=q.value.toLowerCase().split(/\\s+/).filter(Boolean);
if(!t.length){{res.innerHTML='';return;}}
res.innerHTML=F.filter(f=>t.every(w=>(f[0]+' '+f[2]).toLowerCase().includes(w))).slice(0,15)
.map(f=>'<a href="/mutual-funds/'+f[1]+'.html">'+f[0]+'<span>'+f[2]+'</span></a>').join('');}});
</script>
"""
    return head(title, desc, url, [bcs]) + body + foot(asof)

# ------------------------------------------------------------------ main
def main(refresh_data=False):
    fj = CACHE / "funds.json"
    funds = build(refresh=True) if refresh_data or not fj.exists() else json.loads(fj.read_text())
    for x in funds:   # json turns int calendar keys into strings
        for p in "DR":
            if p in x: x[p]["cal"] = {int(k): v for k, v in x[p]["cal"].items()}
    asof = max(plan(x)["date"] for x in funds)
    # drop funds whose NAV stopped updating (merged/wound up)
    cutoff = (dt.date.fromisoformat(asof) - dt.timedelta(days=10)).isoformat()
    funds = [x for x in funds if plan(x)["date"] >= cutoff]
    cats, amcs = {}, {}
    for x in funds:
        cats.setdefault(x["cat"], []).append(x); amcs.setdefault(x["amc"], []).append(x)
    for d in ("", "category", "amc"): (OUT / d).mkdir(parents=True, exist_ok=True)
    keep = set()
    for x in funds:
        p = OUT / f"{x['slug']}.html"; p.write_text(fund_page(x, cats, asof), encoding="utf-8"); keep.add(p)
    for c, fs in cats.items():
        p = OUT / "category" / f"{c}.html"; p.write_text(cat_page(c, fs, asof), encoding="utf-8"); keep.add(p)
    for a, fs in amcs.items():
        p = OUT / "amc" / f"{slugify(a)}.html"; p.write_text(amc_page(a, fs, asof), encoding="utf-8"); keep.add(p)
    p = OUT / "index.html"; p.write_text(hub(funds, cats, amcs, asof), encoding="utf-8"); keep.add(p)
    for old in OUT.rglob("*.html"):
        if old not in keep: old.unlink()
    # data for the CAS analyser
    data = ROOT / "tools" / "data"; data.mkdir(parents=True, exist_ok=True)
    isin = json.loads((CACHE / "isin.json").read_text())
    perf = {x["slug"]: [x["name"], x["cat"], *(round(plan(x).get(k) or 0, 4) if plan(x).get(k) is not None else None for k in ("r1", "r3", "r5"))] for x in funds}
    (data / "funds.json").write_text(J({"asof": asof, "isin": isin, "perf": perf, "cats": {c[0]: [c[1], c[2]] for c in CATS}}), encoding="utf-8")
    # sitemap
    urls = [f"{SITE}/mutual-funds/"] + [f"{SITE}/mutual-funds/category/{c}.html" for c in cats] + \
           [f"{SITE}/mutual-funds/amc/{slugify(a)}.html" for a in amcs] + [f"{SITE}/mutual-funds/{x['slug']}.html" for x in funds]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{u}</loc><lastmod>{asof}</lastmod><changefreq>weekly</changefreq></url>\n" for u in urls) + "</urlset>\n"
    (ROOT / "sitemap-funds.xml").write_text(sm, encoding="utf-8")
    print(f"built {len(funds)} fund pages, {len(cats)} categories, {len(amcs)} AMCs, hub; asof {asof}")
    return urls

if __name__ == "__main__":
    import sys
    main("--refresh" in sys.argv)
