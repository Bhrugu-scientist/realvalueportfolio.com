#!/usr/bin/env python3
"""
Internal links between articles. build_index.build() runs this after every publish.

1. repair(): the article writer sometimes links to guides that don't exist.
   Known ones are pointed at the right article (ALIAS); anything else that
   leads nowhere becomes plain text.
2. relate(): every article ends with a "Read next" block. Existing blocks are
   kept as they are, so a daily publish only touches the new article and the few
   guides that link to it.

python3 _generator/links.py            repair + relate
python3 _generator/links.py --rebuild  recalculate every "Read next" block
"""
import html
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOG = ROOT / "blog"
OWN, MIN_IN, MAX = 4, 3, 7   # links per new block, inbound links wanted, block limit

ALIAS = {
    "flexi-cap-vs-multi-cap": "multi-cap-vs-flexi-cap",
    "power-of-compounding-sip": "power-of-compounding",
    "nre-vs-nro-account": "nre-vs-nro-account-guide",
    "sortino-ratio": "sortino-ratio-explained",
    "risk-profile": "risk-profiling-before-investing",
    "annual-portfolio-review-checklist": "how-to-rebalance-your-portfolio-once-a-year",
    "asset-allocation-basics": "emergency-goals-wealth-3-layer-plan",
    "chasing-last-years-winner-fund": "recency-bias-and-your-portfolio",
    "child-education-planning": "child-education-planning-india",
    "direct-vs-regular-mutual-fund-plans": "direct-vs-regular-mutual-fund-plan",
    "direct-vs-regular-mutual-fund": "direct-vs-regular-mutual-fund-plan",
    "direct-vs-regular-mutual-funds": "direct-vs-regular-mutual-fund-plan",
    "emergency-fund-how-much-where": "how-much-emergency-fund-do-you-actually-need",
    "emergency-fund-where-to-park": "how-much-emergency-fund-do-you-actually-need",
    "expense-ratio-direct-vs-regular": "expense-ratio-how-much-is-too-much",
    "expense-ratio-explained": "expense-ratio-how-much-is-too-much",
    "how-many-mutual-funds-should-i-own": "how-many-mutual-funds-should-you-hold",
    "how-much-corpus-do-i-need-to-retire": "retirement-corpus-calculator-honest-number",
    "how-mutual-fund-distributors-are-paid": "mutual-fund-distributor-vs-investment-adviser",
    "how-to-build-a-mutual-fund-portfolio": "how-to-build-a-3-fund-portfolio",
    "how-to-choose-a-mutual-fund": "how-to-check-if-your-mutual-fund-is-good",
    "how-to-choose-mutual-fund-category": "best-funds-for-5-10-20-year-goal",
    "how-to-choose-mutual-fund": "choose-first-mutual-fund",
    "how-to-start-sip": "how-to-start-sip-online-step-by-step",
    "how-to-track-your-mutual-fund-portfolio-correctly": "consolidated-account-statement-cas",
    "large-cap-vs-flexi-cap-fund": "large-cap-vs-flexi-cap",
    "ltcg-mutual-funds": "ltcg-vs-stcg-mutual-funds-2026-rules",
    "ltcg-stcg-mutual-funds-explained": "ltcg-vs-stcg-mutual-funds-2026-rules",
    "ltcg-tax-mutual-funds": "ltcg-vs-stcg-mutual-funds-2026-rules",
    "ltcg-vs-stcg-mutual-funds": "ltcg-vs-stcg-mutual-funds-2026-rules",
    "lump-sum-vs-sip-which-is-better": "sip-vs-lumpsum",
    "lump-sum-vs-sip": "sip-vs-lumpsum",
    "lumpsum-vs-sip": "sip-vs-lumpsum",
    "market-crash-what-to-do": "how-to-invest-during-a-market-crash",
    "nri-investment-options-india": "nri-mutual-fund-investment-guide",
    "nri-kyc-and-folio-setup": "kyc-for-nri-investors",
    "nri-mutual-fund-investment-india": "nri-mutual-fund-investment-guide",
    "nri-mutual-fund-taxation-india": "nri-mutual-fund-taxation-and-tds",
    "portfolio-review-checklist": "how-to-rebalance-your-portfolio-once-a-year",
    "retirement-corpus-calculator": "retirement-corpus-calculator-honest-number",
    "rupee-cost-averaging": "what-is-a-sip-and-how-does-it-actually-work",
    "rupees-1-crore-mutual-fund-sip-timeline": "vadodara-salaried-families-1-crore-corpus-75000-salary",
    "safe-withdrawal-rate-india": "how-to-never-run-out-of-money-in-retirement",
    "should-i-redeem-before-march-31": "tax-harvesting-ltcg-booking",
    "signs-you-need-to-review-your-portfolio": "fund-underperformance-real-red-flag",
    "sip-for-beginners-gujarat": "best-sip-plans-for-gujarat-investors",
    "sip-for-nri-building-wealth-from-abroad": "sip-from-abroad-how-it-works",
    "sip-interruption-recovery": "how-to-pause-stop-change-sip-without-breaking-plan",
    "sip-step-up-explained": "step-up-top-up-sip",
    "sip-step-up-strategy": "step-up-top-up-sip",
    "sip-step-up-why-it-matters": "step-up-top-up-sip",
    "sip-vs-lump-sum-mutual-fund": "sip-vs-lumpsum",
    "sip-vs-lump-sum": "sip-vs-lumpsum",
    "sip-vs-lumpsum-investing": "sip-vs-lumpsum",
    "step-up-sip-vs-flat-sip": "step-up-top-up-sip",
    "step-up-sip-vs-normal-sip": "step-up-top-up-sip",
    "swp-vs-dividend-income": "swp-monthly-income",
    "swp-vs-dividend-mutual-fund": "swp-monthly-income",
    "swp-vs-dividend-mutual-funds": "swp-monthly-income",
    "swp-vs-dividend-plans": "swp-monthly-income",
    "swp-vs-fixed-deposit-income": "swp-monthly-income",
    "what-is-nav": "what-is-nav-in-mutual-funds",
    "when-to-redeem-mutual-funds": "how-to-redeem-mutual-fund-and-when-not-to",
}

# Local guides also point at the matching service page.
LOCAL = [
    (r"surat", "/mutual-fund-distributor-surat.html", "Mutual fund distributor for Surat families"),
    (r"vadodara", "/mutual-fund-distributor-vadodara.html", "Mutual fund distributor for Vadodara families"),
    (r"ahmedabad", "/mutual-fund-distributor-ahmedabad.html", "Mutual fund distributor for Ahmedabad families"),
    (r"bharuch|ankleshwar|dahej", "/mutual-fund-distributor-bharuch.html", "Mutual fund distributor in Bharuch"),
    (r"gujarat", "/mutual-fund-distributor-gujarat.html", "Mutual fund distributor in Gujarat"),
]

STOP = set("a an and are as at be but by can do does for from how i in india indian investors is it its mutual fund "
           "funds of on or should that the their to vs what when where which who why with without you your actually "
           "really explained guide 2026 2027 invest investing investment money better".split())
BLOCK = re.compile(r"\n?  <!--rel-->.*?<!--/rel-->\n", re.S)
LINK = re.compile(r'<a\b[^>]*?href="([^"]+)"[^>]*>(.*?)</a>', re.S)


def words(s):
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 1]


def load(merged):
    arts = {}
    for f in sorted(BLOG.glob("*.html")):
        if f.stem in merged:
            continue
        t = f.read_text(encoding="utf-8")
        m = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
        arts[f.stem] = {"t": t, "old": t, "h1": html.unescape(re.sub(r"<[^>]+>", "", m.group(1)).strip()) if m else f.stem}
    return arts


def repair(arts, merged):
    fixed = unlinked = 0

    def sub(m):
        nonlocal fixed, unlinked
        href, text = m.group(1), m.group(2)
        path = re.sub(r"^https://realvalueportfolio\.com", "", href)
        if re.match(r"[a-z]+:|#|//", path) or not path.split("#")[0].endswith(".html"):
            return m.group(0)
        clean = path.split("#")[0]
        target = ROOT / clean.lstrip("/") if clean.startswith("/") else BLOG / clean
        slug = target.stem
        new = merged.get(slug) if target.parent.resolve() == BLOG.resolve() else None
        if not new and target.exists():
            return m.group(0)
        new = new or ALIAS.get(slug)
        if new and (BLOG / f"{new}.html").exists():
            fixed += 1
            return m.group(0).replace(f'href="{href}"', f'href="/blog/{new}.html"')
        unlinked += 1
        return text

    for a in arts.values():
        a["t"] = LINK.sub(sub, a["t"])
    return fixed, unlinked


def relate(arts, cats, rebuild=False):
    vec, df = {}, Counter()
    for s, a in arts.items():
        body = BLOCK.sub("", a["t"])
        body = body[body.find("<h1"):].split('class="cta"')[0]
        body = html.unescape(re.sub(r"(?s)<(script|style).*?</\1>|<[^>]+>", " ", body))
        tf = Counter(words(body))
        vec[s] = Counter({w: 1 + math.log(c) for w, c in tf.items()})
        for w in words(s.replace("-", " ") + " " + a["h1"]):
            vec[s][w] += 3   # the topic counts more than passing mentions
        df.update(set(vec[s]))
    n = len(arts)
    idf = {w: math.log(1 + n / c) for w, c in df.items()}
    norm = {s: math.sqrt(sum((c * idf[w]) ** 2 for w, c in v.items())) or 1 for s, v in vec.items()}

    def sim(a, b):
        dot = sum(c * vec[b][w] * idf[w] ** 2 for w, c in vec[a].items() if w in vec[b])
        return dot / (norm[a] * norm[b]) + (0.02 if cats(a) == cats(b) else 0)

    near = {s: sorted((o for o in arts if o != s), key=lambda o: (-sim(s, o), o)) for s in arts}

    rel = {}
    for s, a in arts.items():
        m = None if rebuild else BLOCK.search(a["t"])
        old = [x for x in re.findall(r'href="/blog/([^"]+)\.html"', m.group(0)) if x in arts] if m else []
        rel[s] = old or near[s][:OWN]

    inbound = defaultdict(set)
    for s, a in arts.items():
        body = BLOCK.sub("", a["t"])
        for x in re.findall(r'href="(?:https://realvalueportfolio\.com)?/blog/([^"#]+)\.html', body):
            if x != s:
                inbound[x].add(s)
        for x in rel[s]:
            inbound[x].add(s)
    for s in arts:
        for o in near[s]:
            if len(inbound[s]) >= MIN_IN:
                break
            if o not in inbound[s] and len(rel[o]) < MAX:
                rel[o].append(s)
                inbound[s].add(o)

    for s, a in arts.items():
        items = [(f"/blog/{x}.html", arts[x]["h1"]) for x in rel[s]]
        items += [(u, label) for pat, u, label in LOCAL if re.search(pat, s)][:1]
        block = ('\n  <!--rel--><nav class="rel" aria-label="Read next"><h2>Read next</h2><ul>' +
                 "".join(f'<li><a href="{u}">{html.escape(h, quote=False)}</a></li>' for u, h in items) +
                 "</ul></nav><!--/rel-->\n")
        t = BLOCK.sub("", a["t"])
        i = next((k for k in (t.find(x) for x in ('  <div class="share"', '<div class="share"', '<div id="rv-comments"',
                                                  '<div class="disc"')) if k > 0), -1)
        if i < 0:
            print("links: nowhere to put the block in", s, file=sys.stderr)
            continue
        a["t"] = t[:i].rstrip() + "\n" + block + "\n" + t[i:]
    return inbound


def run(rebuild=False):
    import build_index as bi
    arts = load(bi.MERGED)
    fixed, unlinked = repair(arts, bi.MERGED)
    inbound = relate(arts, lambda s: next(c[0] for c in bi.CATS if c[3](s)), rebuild)
    changed = 0
    for s, a in arts.items():
        if a["t"] != a["old"]:
            (BLOG / f"{s}.html").write_text(a["t"], encoding="utf-8")
            changed += 1
    low = min(len(inbound[s]) for s in arts)
    print(f"links: {changed} articles changed, {fixed} links repaired, {unlinked} unlinked, fewest inbound {low}")


if __name__ == "__main__":
    run("--rebuild" in sys.argv)
