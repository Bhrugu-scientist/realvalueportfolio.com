#!/usr/bin/env python3
"""
Fund data for /mutual-funds/: AMFI NAVAll (every open-ended scheme, category, plan, ISIN)
+ full daily NAV history from api.mfapi.in, cached in _generator/.cache/nav/.
Computes returns, SIP XIRR, calendar-year returns, worst fall, rolling 3y returns.
Writes _generator/.cache/funds.json and isin map for the CAS analyser.
"""
import json, re, time, math, datetime as dt, concurrent.futures as cf, urllib.request
from pathlib import Path

GEN = Path(__file__).resolve().parent
CACHE = GEN / ".cache"; NAV = CACHE / "nav"
NAVALL_URL = "https://portal.amfiindia.com/spages/NAVAll.txt"
MASTER_URL = "https://portal.amfiindia.com/DownloadSchemeData_Po.aspx?mf=0"
UA = {"User-Agent": "Mozilla/5.0 (realvalueportfolio.com fund pages)"}

# canonical categories: (slug, display name, group). Order matters (first keyword match wins).
CATS = [
    ("large-and-mid-cap", "Large & Mid Cap Fund", "Equity", ["large & mid", "large and mid"]),
    ("flexi-cap", "Flexi Cap Fund", "Equity", ["flexi cap"]),
    ("multi-cap", "Multi Cap Fund", "Equity", ["multi cap"]),
    ("large-cap", "Large Cap Fund", "Equity", ["large cap"]),
    ("mid-cap", "Mid Cap Fund", "Equity", ["mid cap"]),
    ("small-cap", "Small Cap Fund", "Equity", ["small cap"]),
    ("elss-tax-saver", "ELSS Tax Saver Fund", "Equity", ["elss"]),
    ("focused", "Focused Fund", "Equity", ["focused"]),
    ("value", "Value Fund", "Equity", ["value fund"]),
    ("contra", "Contra Fund", "Equity", ["contra"]),
    ("dividend-yield", "Dividend Yield Fund", "Equity", ["dividend yield"]),
    ("sectoral-thematic", "Sectoral & Thematic Fund", "Equity", ["sectoral", "thematic"]),
    ("aggressive-hybrid", "Aggressive Hybrid Fund", "Hybrid", ["aggressive hybrid"]),
    ("balanced-advantage", "Balanced Advantage Fund", "Hybrid", ["balanced advantage", "dynamic asset allocation"]),
    ("multi-asset-allocation", "Multi Asset Allocation Fund", "Hybrid", ["multi asset"]),
    ("arbitrage", "Arbitrage Fund", "Hybrid", ["arbitrage"]),
    ("equity-savings", "Equity Savings Fund", "Hybrid", ["equity savings"]),
    ("conservative-hybrid", "Conservative Hybrid Fund", "Hybrid", ["conservative hybrid"]),
    ("balanced-hybrid", "Balanced Hybrid Fund", "Hybrid", ["balanced hybrid"]),
    ("overnight", "Overnight Fund", "Debt", ["overnight"]),
    ("liquid", "Liquid Fund", "Debt", ["liquid"]),
    ("money-market", "Money Market Fund", "Debt", ["money market"]),
    ("ultra-short-duration", "Ultra Short Duration Fund", "Debt", ["ultra short"]),
    ("low-duration", "Low Duration Fund", "Debt", ["low duration"]),
    ("short-duration", "Short Duration Fund", "Debt", ["short duration", "short term"]),
    ("medium-to-long-duration", "Medium to Long Duration Fund", "Debt", ["medium to long"]),
    ("medium-duration", "Medium Duration Fund", "Debt", ["medium duration", "medium term"]),
    ("long-duration", "Long Duration Fund", "Debt", ["long duration", "long term fund"]),
    ("dynamic-bond", "Dynamic Bond Fund", "Debt", ["dynamic bond", "dynamic term"]),
    ("corporate-bond", "Corporate Bond Fund", "Debt", ["corporate bond"]),
    ("banking-and-psu", "Banking and PSU Fund", "Debt", ["banking and psu", "banking & psu"]),
    ("credit-risk", "Credit Risk Fund", "Debt", ["credit risk"]),
    ("gilt-10y", "Gilt Fund with 10 Year Constant Duration", "Debt", ["constant maturity", "constant duration"]),
    ("gilt", "Gilt Fund", "Debt", ["gilt"]),
    ("floater", "Floater Fund", "Debt", ["floating", "floater"]),
    ("index-equity", "Equity Index Fund", "Index", ["index funds - equity", "other scheme - index funds"]),
    ("index-debt", "Debt Index Fund", "Index", ["index funds - debt"]),
    ("index-hybrid", "Hybrid Index Fund", "Index", ["index funds - hybrid"]),
    ("fof-overseas", "Overseas Fund of Funds", "Other", ["overseas"]),
    ("fof-domestic", "Domestic Fund of Funds", "Other", ["fof domestic", "fund of funds scheme (domestic)"]),
    ("retirement", "Retirement Fund", "Solution", ["retirement"]),
    ("childrens", "Children's Fund", "Solution", ["children"]),
    ("life-cycle", "Life Cycle Fund", "Solution", ["life cycle"]),
]
CAT = {c[0]: c for c in CATS}

def canon_cat(header):
    h = header.lower().replace("’", "'")
    if not h.startswith("open ended") or "etf" in h or "exchange traded" in h:
        return None
    inner = h[h.find("(") + 1:].rstrip(")")
    for slug, _, _, keys in CATS:
        if any(k in inner for k in keys):
            return slug
    return None

STRIP = re.compile(r"\s*[-–(,]\s*(direct|regular|growth|idcw|dividend|bonus|payout|reinvest|plan|option)\b.*$", re.I)
ACR = {"HDFC","ICICI","SBI","UTI","DSP","ITI","PSU","ELSS","LIC","HSBC","IDFC","IDBI","JM","PGIM","BNP","IT","MNC","ESG","NASDAQ","US","USA","S&P","FMCG","PSE","CPSE","BSE","NSE","AMC","MF","FOF","ETF","TRI","NIFTY","II","III","IV","PPFAS","NJ","AI","EV","BFSI","ABSL","CRISIL","SDL","G-SEC","GILT","SME"}
SMALL = {"of","and","in","the","for","to","with","a","an","on"}
def tidy(n):
    if sum(c.isupper() for c in n) > .7 * sum(c.isalpha() for c in n):
        w = []
        for i, t in enumerate(n.split(" ")):
            u = t.upper().strip("()-,")
            if u in ACR and u != "NIFTY" and u != "GILT": w.append(t.upper())
            elif t.lower() in SMALL and i: w.append(t.lower())
            else: w.append(t[:1].upper() + t[1:].lower())
        n = " ".join(w)
    n = " ".join(t[:1] + t[1:].lower() if len(t) >= 4 and t.isupper() and t.strip("()-,") not in ACR else t for t in n.split(" "))
    return re.sub(r"\bfund\b", "Fund", n)

def base_name(name):
    n = STRIP.sub("", name).strip(" -")
    return tidy(re.sub(r"\s+", " ", n))

def slugify(s):
    s = s.lower().replace("&", " and ").replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def fetch(url, tries=7):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1: raise
            time.sleep((15 if "429" in str(e) else 2) * (i + 1))

def parse_master(text):
    """code -> (scheme base name, scheme NAV name with plan/option)"""
    import csv, io
    out = {}
    for r in csv.reader(io.StringIO(text)):
        if len(r) < 6 or not r[1].strip().isdigit(): continue
        out[int(r[1])] = (r[2].strip(), r[5].strip())
    return out

def parse_navall(text, master=None):
    """-> rows: dict(code, isin, isin2, name, plan('D'/'R'), growth(bool), cat, amc, nav, date)"""
    cat = amc = None; rows = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("Scheme Code"): continue
        if ";" not in ln:
            if re.search(r"Schemes?\s*\(", ln) or ln.startswith(("Open Ended", "Close Ended", "Interval")): cat = ln
            else: amc = ln
            continue
        p = ln.split(";")
        if len(p) < 8: continue
        code, isin, isin2, name, plan, opt, nav, date = p[:8]
        base = None
        if master and int(code) in master:
            base, navname = master[int(code)]
            if navname: name = navname
        full = f"{name} {plan} {opt}".lower()
        d = "direct" in full
        growth = ("growth" in full) and not re.search(r"idcw|dividend|bonus|payout|reinvest", full)
        try: navf = float(nav)
        except ValueError: navf = None
        rows.append(dict(code=int(code), base=tidy(base) if base else None, isin=isin if isin.startswith("INF") else None,
                         isin2=isin2 if isin2.startswith("INF") else None, name=name,
                         plan="D" if d else "R", growth=growth, catraw=cat, cat=canon_cat(cat or ""),
                         amc=amc, nav=navf, date=date))
    return rows

def families(rows):
    fam = {}
    for r in rows:
        if not (r["cat"] and r["growth"] and r["nav"]): continue
        if re.search(r"segregat|existing number|unclaimed|fmp|fixed (maturity|term)|interval|close ended|series \d", r["name"], re.I): continue
        b = r["base"] or base_name(r["name"]); key = (r["amc"], b.lower())
        f = fam.setdefault(key, dict(name=b, amc=r["amc"], cat=r["cat"], D=None, R=None))
        if f[r["plan"]] is None: f[r["plan"]] = r
    return list(fam.values())

def load_hist(code, refresh):
    f = NAV / f"{code}.json"
    if f.exists() and not refresh and time.time() - f.stat().st_mtime < 6 * 86400:
        return json.loads(f.read_text())
    data = json.loads(fetch(f"https://api.mfapi.in/mf/{code}"))
    h = [(x["date"], float(x["nav"])) for x in data.get("data", []) if float(x["nav"]) > 0]
    h = [(dt.datetime.strptime(d, "%d-%m-%Y").date().isoformat(), v) for d, v in h]
    h.sort()
    out = dict(meta=data.get("meta", {}), h=h)
    f.write_text(json.dumps(out))
    return out

# ------------------------------------------------------------------ metrics
def at_or_before(h, day):
    lo, hi = 0, len(h) - 1
    if h[0][0] > day: return None
    while lo < hi:
        m = (lo + hi + 1) // 2
        if h[m][0] <= day: lo = m
        else: hi = m - 1
    return h[lo]

def shift(d, years=0, months=0):
    y, m = d.year + years, d.month + months
    y += (m - 1) // 12; m = (m - 1) % 12 + 1
    day = min(d.day, [31, 29 if y % 4 == 0 and (y % 100 or y % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1])
    return dt.date(y, m, day)

def cagr(h, years):
    end = dt.date.fromisoformat(h[-1][0]); start = shift(end, -years)
    p = at_or_before(h, start.isoformat())
    if not p or (start - dt.date.fromisoformat(p[0])).days > 7: return None
    return (h[-1][1] / p[1]) ** (1 / years) - 1

def xirr(flows):
    def f(r): return sum(a / (1 + r) ** ((d - flows[0][0]).days / 365) for d, a in flows)
    lo, hi = -0.99, 5.0
    if f(lo) * f(hi) > 0: return None
    for _ in range(200):
        m = (lo + hi) / 2
        if f(lo) * f(m) <= 0: hi = m
        else: lo = m
    return (lo + hi) / 2

def sip(h, years, amt=10000):
    end = dt.date.fromisoformat(h[-1][0]); start = shift(end, -years)
    if h[0][0] > start.isoformat(): return None
    units = 0; flows = []
    for k in range(years * 12):
        d = shift(start, months=k)
        p = at_or_before(h, d.isoformat())
        units += amt / p[1]; flows.append((d, -amt))
    val = units * h[-1][1]; flows.append((end, val))
    return dict(invested=amt * years * 12, value=round(val), xirr=xirr(flows))

def calendar(h):
    out = {}
    first = int(h[0][0][:4]); last = int(h[-1][0][:4])
    for y in range(first + 1, last + 1):
        a = at_or_before(h, f"{y-1}-12-31"); b = at_or_before(h, f"{y}-12-31")
        if a and b and a[0][:4] == str(y - 1):
            out[y] = b[1] / a[1] - 1 if y < last else None
    ytd = at_or_before(h, f"{last-1}-12-31")
    if ytd and ytd[0][:4] == str(last - 1): out[last] = h[-1][1] / ytd[1] - 1
    return {k: v for k, v in out.items() if v is not None}

def drawdown(h):
    peak = h[0]; worst = (0, None, None, None)
    for d, v in h:
        if v > peak[1]: peak = (d, v)
        dd = v / peak[1] - 1
        if dd < worst[0]: worst = (dd, peak[0], d, None)
    if worst[1] is None: return None
    dd, pd, td, _ = worst; pv = dict(h)[pd]
    rec = next((d for d, v in h if d > td and v >= pv), None)
    return dict(fall=dd, peak=pd, trough=td, recovered=rec)

def rolling3(h):
    end = dt.date.fromisoformat(h[-1][0])
    vals = []
    d = shift(dt.date.fromisoformat(h[0][0]), 3)
    while d <= end:
        a = at_or_before(h, shift(d, -3).isoformat()); b = at_or_before(h, d.isoformat())
        if a and b: vals.append((b[1] / a[1]) ** (1 / 3) - 1)
        d = shift(d, months=1)
    if len(vals) < 12: return None
    vals.sort()
    return dict(n=len(vals), min=vals[0], med=vals[len(vals) // 2], max=vals[-1],
                neg=sum(v < 0 for v in vals) / len(vals), over12=sum(v > .12 for v in vals) / len(vals))

def growth_series(h, years=5, pts=60):
    end = dt.date.fromisoformat(h[-1][0]); start = max(shift(end, -years), dt.date.fromisoformat(h[0][0]))
    s = at_or_before(h, start.isoformat()) or h[0]
    out = []
    for k in range(pts + 1):
        d = start + (end - start) * k / pts
        p = at_or_before(h, d.isoformat())
        out.append((d.isoformat(), round(10000 * p[1] / s[1])))
    return out

def metrics(hist):
    h = hist["h"]
    if len(h) < 200: return None
    m = dict(nav=h[-1][1], date=h[-1][0], start=h[0][0])
    for y in (1, 3, 5, 10): m[f"r{y}"] = cagr(h, y)
    yrs = (dt.date.fromisoformat(h[-1][0]) - dt.date.fromisoformat(h[0][0])).days / 365.25
    m["si"] = (h[-1][1] / h[0][1]) ** (1 / yrs) - 1 if yrs >= 1 else None
    m["sip3"] = sip(h, 3); m["sip5"] = sip(h, 5)
    m["cal"] = calendar(h); m["dd"] = drawdown(h); m["roll3"] = rolling3(h)
    m["g5"] = growth_series(h)
    return m

def build(refresh=False, limit=None):
    NAV.mkdir(parents=True, exist_ok=True)
    raw = fetch(NAVALL_URL).decode("utf-8", "replace")
    (CACHE / "NAVAll.txt").write_text(raw, encoding="utf-8")
    try:
        mt = fetch(MASTER_URL).decode("utf-8", "replace"); (CACHE / "master.csv").write_text(mt, encoding="utf-8")
    except Exception as e:
        print("  scheme master unavailable:", e); mt = (CACHE / "master.csv").read_text(encoding="utf-8") if (CACHE / "master.csv").exists() else ""
    rows = parse_navall(raw, parse_master(mt))
    fams = families(rows)
    if limit: fams = fams[:limit]
    codes = sorted({f[p]["code"] for f in fams for p in "DR" if f[p]})
    print(f"{len(rows)} rows, {len(fams)} fund families, {len(codes)} histories")
    hist = {}
    with cf.ThreadPoolExecutor(4) as ex:
        futs = {ex.submit(load_hist, c, refresh): c for c in codes}
        for i, fu in enumerate(cf.as_completed(futs), 1):
            try: hist[futs[fu]] = fu.result()
            except Exception as e: print("  fail", futs[fu], e)
            if i % 250 == 0: print(f"  {i}/{len(codes)}")
    out = []
    for f in fams:
        rec = dict(name=f["name"], amc=f["amc"], cat=f["cat"])
        for p in "DR":
            r = f[p]
            if r and r["code"] in hist:
                m = metrics(hist[r["code"]])
                if m: rec[p] = dict(code=r["code"], isin=r["isin"], **m)
        if "D" in rec or "R" in rec: out.append(rec)
    # unique slugs
    seen = {}
    for rec in sorted(out, key=lambda r: (r["name"].lower(), r["amc"])):
        s = slugify(rec["name"])
        if not s.endswith("fund") and "fund" not in s: s += "-fund"
        if s in seen: s = slugify(rec["name"] + " " + rec["amc"].replace("Mutual Fund", ""))
        seen[s] = 1; rec["slug"] = s
    # ISIN map for the CAS analyser: every open-ended ISIN -> fund slug / category / plan
    slug_of = {(f["amc"], f["name"].lower()): None for f in fams}
    byfam = {(r["amc"], r["name"].lower()): r for r in out}
    isin = {}
    for r in rows:
        if not r["cat"]: continue
        rec = byfam.get((r["amc"], (r["base"] or base_name(r["name"])).lower()))
        for i in (r["isin"], r["isin2"]):
            if i: isin[i] = [rec["slug"] if rec else None, r["cat"], r["plan"], r["base"] or base_name(r["name"]), r["code"], r["nav"]]
    (CACHE / "funds.json").write_text(json.dumps(out))
    (CACHE / "isin.json").write_text(json.dumps(isin, separators=(",", ":")))
    print(f"funds.json: {len(out)} funds; isin map: {len(isin)}")
    return out

if __name__ == "__main__":
    import sys
    build(refresh="--refresh" in sys.argv, limit=int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None)
