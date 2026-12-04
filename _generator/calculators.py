#!/usr/bin/env python3
"""
Builds the calculator suite at /calculators/*.html (national, tool-intent search).
Each page: working calculator, method explained, worked example, FAQ schema,
WhatsApp CTA (rv-site.js), AMFI disclaimer. Re-run after editing; idempotent.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "calculators"
SITE = "https://realvalueportfolio.com"
DATE = "2026-12-05"
DISC = ("Mutual fund investments are subject to market risks. Read all scheme related documents carefully. "
        "Results are illustrations based on the rates you enter, not a promise of returns. "
        "Real Value — AMFI Registered Mutual Fund Distributor, ARN 24454.")

CSS = """
.calc{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px;margin:0 0 28px}
.calc .row{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.calc label{display:block;font-size:14px;font-weight:600;margin-bottom:6px}
.calc input{width:100%;font:inherit;font-size:17px;padding:10px 12px;border:1px solid var(--line);border-radius:10px}
.res{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-top:18px}
.res div{background:#f4f9f6;border-radius:10px;padding:14px}
.res small{display:block;color:var(--muted);font-size:13px}
.res b{font-size:22px}
.calcs{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:0 0 28px}
.calcs a{display:block;border:1px solid var(--line);border-radius:12px;padding:16px;text-decoration:none;color:var(--ink);background:#fff}
.calcs a b{display:block;color:var(--green);margin-bottom:4px}
@media (max-width:600px){.calc .row{grid-template-columns:1fr}h1{font-size:32px}}
"""

JS_LIB = r"""
const $=id=>document.getElementById(id), v=id=>parseFloat($(id).value)||0;
const mi=r=>Math.pow(1+r/100,1/12)-1;
function inr(x){x=Math.round(x);if(Math.abs(x)>=1e7)return '₹'+(x/1e7).toFixed(2)+' crore';if(Math.abs(x)>=1e5)return '₹'+(x/1e5).toFixed(2)+' lakh';return '₹'+x.toLocaleString('en-IN');}
function table(head,rows){return '<table class="tbl"><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</table>';}
function sipFV(m,r,y,step){let i=mi(r),val=0,amt=m,inv=0,rows=[];for(let k=1;k<=y;k++){for(let j=0;j<12;j++){val=(val+amt)*(1+i);inv+=amt;}rows.push([k,inr(amt),inr(inv),inr(val)]);amt*=1+step/100;}return {val,inv,rows};}
"""

C = []

C.append(dict(
    slug="step-up-sip-calculator",
    name="Step-Up SIP Calculator",
    title="Step-Up SIP Calculator: See What Raising Your SIP Every Year Adds",
    desc="Free step-up SIP calculator for India. Enter your monthly SIP, yearly step-up %, years and expected return to see the corpus vs a flat SIP, year by year.",
    answer="A step-up SIP raises your monthly amount by a fixed percentage every year, usually in line with your salary. At an assumed 12% return, ₹10,000 a month for 20 years grows to about ₹92 lakh flat, and to about ₹1.86 crore with a 10% yearly step-up.",
    inputs=[("m", "Monthly SIP (₹)", 10000), ("s", "Yearly step-up (%)", 10), ("y", "Years", 20), ("r", "Expected return (% a year)", 12)],
    compute=r"""const a=sipFV(v('m'),v('r'),v('y'),v('s')), f=sipFV(v('m'),v('r'),v('y'),0);
out([['Corpus with step-up',inr(a.val)],['You invest',inr(a.inv)],['Flat SIP corpus',inr(f.val)],['Extra from step-up',inr(a.val-f.val)]],
table(['Year','Monthly SIP','Invested so far','Value'],a.rows));""",
    method="<p>Each month's instalment is invested at the start of the month and grows at the monthly equivalent of your annual return: (1 + r)<sup>1/12</sup> − 1. After every 12 instalments the SIP rises by your step-up percentage. The flat SIP comparison uses the same return with no step-up.</p>",
    example="<p>₹10,000 a month, stepped up 10% a year, for 20 years at an assumed 12%: you invest about ₹68.7 lakh and end with about ₹1.86 crore. The same ₹10,000 without a step-up: ₹24 lakh invested, about ₹92 lakh at the end. More in <a href=\"/blog/step-up-top-up-sip.html\">step-up and top-up SIPs</a>.</p>",
    faq=[("What is a good step-up percentage for a SIP?", "Many investors match it to their expected salary rise, commonly 5% to 10% a year. Even 5% makes a large difference over 15 to 20 years."),
         ("Can I set an automatic step-up on my SIP?", "Yes. Most fund houses offer a top-up or step-up facility when you register the SIP, by a fixed amount or percentage each year."),
         ("Is the step-up SIP return guaranteed?", "No. The calculator shows what happens at the return you enter. Actual mutual fund returns vary and can be negative in some years.")],
))

C.append(dict(
    slug="sip-goal-calculator",
    name="SIP Goal Calculator",
    title="SIP Goal Calculator: How Much SIP Do I Need for My Target?",
    desc="How much SIP do you need for ₹1 crore, a house or your child's education? Enter the target, years and expected return to get the monthly SIP, with or without step-up.",
    answer="Enter the amount you need, when you need it, and an assumed return. At 12% a year, ₹1 crore in 15 years needs about ₹21,000 a month as a flat SIP, or about ₹12,100 a month to start if you raise it 10% every year.",
    inputs=[("t", "Target amount (₹)", 10000000), ("y", "Years", 15), ("r", "Expected return (% a year)", 12), ("s", "Yearly step-up (%) — 0 for flat", 0)],
    compute=r"""let lo=1,hi=v('t'),m=0;for(let k=0;k<80;k++){m=(lo+hi)/2;if(sipFV(m,v('r'),v('y'),v('s')).val<v('t'))lo=m;else hi=m;}
const a=sipFV(m,v('r'),v('y'),v('s'));
out([['Monthly SIP needed',inr(m)],['Total you invest',inr(a.inv)],['Growth',inr(a.val-a.inv)]],table(['Year','Monthly SIP','Invested so far','Value'],a.rows));""",
    method="<p>The calculator searches for the starting monthly SIP whose future value, invested at the start of each month at the monthly equivalent of your annual return, equals your target. If you enter a step-up, the SIP rises by that percentage every 12 months.</p>",
    example="<p>₹1 crore in 15 years at an assumed 12%: a flat SIP of about ₹21,000 a month, or about ₹12,100 a month rising 10% each year. If your goal's cost will rise with inflation, first find its future cost with the <a href=\"/calculators/inflation-calculator.html\">inflation calculator</a>.</p>",
    faq=[("How much SIP is needed for ₹1 crore in 10 years?", "At an assumed 12% a year, about ₹44,600 a month as a flat SIP. A 10% yearly step-up lowers the starting amount to about ₹30,600."),
         ("How much SIP is needed for ₹1 crore in 20 years?", "At an assumed 12% a year, about ₹10,900 a month as a flat SIP."),
         ("Should the target include inflation?", "Yes. A goal that costs ₹50 lakh today will cost much more in 15 years. Inflate the cost first, then calculate the SIP.")],
))

C.append(dict(
    slug="swp-calculator",
    name="SWP Calculator",
    title="SWP Calculator: Monthly Income From Your Mutual Fund Corpus",
    desc="Free SWP (systematic withdrawal plan) calculator. See how long your corpus lasts with a fixed monthly withdrawal, with optional yearly increase for inflation.",
    answer="A systematic withdrawal plan (SWP) pays you a fixed amount from your fund every month while the rest stays invested. At an assumed 8% return, a ₹50 lakh corpus paying ₹30,000 a month rising 5% a year lasts about 18 years.",
    inputs=[("c", "Starting corpus (₹)", 5000000), ("w", "Monthly withdrawal (₹)", 30000), ("g", "Yearly increase in withdrawal (%)", 5), ("r", "Expected return (% a year)", 8), ("y", "Years to show", 30)],
    compute=r"""let i=mi(v('r')),bal=v('c'),w=v('w'),tot=0,rows=[],end=null;
for(let k=1;k<=v('y');k++){for(let j=0;j<12;j++){if(bal<=0)break;bal=bal*(1+i)-w;tot+=w;if(bal<=0&&end===null)end=(k-1)+(j+1)/12;}
rows.push([k,inr(w),inr(tot),inr(Math.max(bal,0))]);w*=1+v('g')/100;if(bal<=0)break;}
out([['Money lasts',end===null?'More than '+v('y')+' years':end.toFixed(1)+' years'],['Total withdrawn',inr(tot)],['Balance left',inr(Math.max(bal,0))]],table(['Year','Monthly withdrawal','Withdrawn so far','Balance'],rows));""",
    method="<p>Each month the balance grows at the monthly equivalent of your annual return, then the withdrawal is taken out. Every 12 months the withdrawal rises by the percentage you enter, to keep up with expenses.</p>",
    example="<p>₹50 lakh, ₹30,000 a month rising 5% a year, at an assumed 8%: the money lasts about 18 years. Hold the withdrawal flat and it lasts much longer. Tax on SWPs is covered in <a href=\"/blog/tax-on-swp-withdrawals.html\">tax on SWP withdrawals</a>.</p>",
    faq=[("What is a safe SWP withdrawal rate?", "It depends on the return, inflation and how long the money must last. Withdrawing less than the expected return keeps the corpus growing; withdrawing more eats into it."),
         ("Is SWP better than an FD for monthly income?", "An SWP from a mutual fund is taxed only on the gains part of each withdrawal, while FD interest is fully taxed at your slab, so an SWP can leave more in hand. The fund's value can fall, unlike an FD."),
         ("Which funds are used for SWP?", "Usually hybrid or debt-oriented funds for the next few years of withdrawals, with longer-term money in equity. The mix depends on your age and needs.")],
))

C.append(dict(
    slug="retirement-calculator",
    name="Retirement Calculator",
    title="Retirement Calculator India: Corpus You Need and the SIP to Get There",
    desc="Free retirement calculator for India. Enter today's monthly expenses, years to retirement, inflation and returns to see the corpus you need and the monthly SIP to build it.",
    answer="Your corpus must pay inflation-rising expenses for your whole retirement. At 6% inflation, ₹50,000 a month today becomes about ₹2.87 lakh a month in 30 years. Lasting 25 years at an assumed 8% return after retirement takes a corpus of about ₹6.9 crore.",
    inputs=[("e", "Monthly expenses today (₹)", 50000), ("n", "Years until retirement", 30), ("d", "Years in retirement", 25), ("inf", "Inflation (% a year)", 6), ("r1", "Return before retirement (%)", 12), ("r2", "Return after retirement (%)", 8), ("s", "Yearly SIP step-up (%)", 10)],
    compute=r"""const e0=v('e')*Math.pow(1+v('inf')/100,v('n'));
let i=mi(v('r2')),g=Math.pow(1+v('inf')/100,1/12)-1,pv=0,w=e0;
for(let k=0;k<v('d')*12;k++){pv+=w/Math.pow(1+i,k);w*=(1+g);}
let lo=1,hi=pv,m=0;for(let k=0;k<80;k++){m=(lo+hi)/2;if(sipFV(m,v('r1'),v('n'),v('s')).val<pv)lo=m;else hi=m;}
const a=sipFV(m,v('r1'),v('n'),v('s'));
out([['Monthly expense at retirement',inr(e0)],['Corpus needed',inr(pv)],['Starting monthly SIP',inr(m)],['Flat SIP instead',inr((()=>{let l=1,h=pv,x=0;for(let k=0;k<80;k++){x=(l+h)/2;if(sipFV(x,v('r1'),v('n'),0).val<pv)l=x;else h=x;}return x;})())]],
table(['Year','Monthly SIP','Invested so far','Value'],a.rows));""",
    method="<p>Step 1: today's expenses are inflated to your retirement year. Step 2: the corpus is the amount that, earning your post-retirement return, can pay those expenses every month for your retirement years while they keep rising with inflation. Step 3: the calculator finds the starting SIP (with your step-up) that grows to that corpus by your pre-retirement return.</p>",
    example="<p>₹50,000 a month today, retiring in 30 years, 25 years of retirement, 6% inflation, assumed 12% before and 8% after retirement: you need about ₹6.9 crore. Retiring early? See <a href=\"/blog/how-to-never-run-out-of-money-in-retirement.html\">how to never run out of money in retirement</a>.</p>",
    faq=[("How much money do I need to retire in India?", "It depends on your expenses, inflation, retirement age and how long the money must last. The calculator works it out from today's monthly expenses."),
         ("What inflation rate should I use for retirement planning?", "Many planners use 6% for household expenses in India, and higher for healthcare. Test a higher rate to see how sensitive the plan is."),
         ("Does EPF or NPS count towards the retirement corpus?", "Yes. Subtract the expected value of EPF, NPS and other savings from the corpus needed, and build the rest through SIPs.")],
))

C.append(dict(
    slug="inflation-calculator",
    name="Inflation Calculator",
    title="Inflation Calculator: What Today's Cost Will Be in the Future",
    desc="Free inflation calculator for India. See what a cost today, like a wedding, college fees or monthly expenses, will cost in 5, 10 or 20 years, and what ₹1 lakh will be worth.",
    answer="At 6% inflation, prices roughly double every 12 years. Something that costs ₹10 lakh today will cost about ₹32 lakh in 20 years, and ₹10 lakh kept in cash will buy only about ₹3.1 lakh of today's goods by then.",
    inputs=[("p", "Cost today (₹)", 1000000), ("inf", "Inflation (% a year)", 6), ("y", "Years", 20)],
    compute=r"""let rows=[];for(let k=5;k<=v('y');k+=5)rows.push([k,inr(v('p')*Math.pow(1+v('inf')/100,k)),inr(v('p')/Math.pow(1+v('inf')/100,k))]);
const fv=v('p')*Math.pow(1+v('inf')/100,v('y'));
out([['Future cost',inr(fv)],['Today\'s money then buys',inr(v('p')/Math.pow(1+v('inf')/100,v('y')))],['Years for prices to double',(72/Math.max(v('inf'),0.1)).toFixed(1)]],table(['Years','Future cost','Buying power of today\'s amount'],rows));""",
    method="<p>Future cost = today's cost × (1 + inflation)<sup>years</sup>. Buying power = today's amount ÷ (1 + inflation)<sup>years</sup>. The doubling time uses the rule of 72.</p>",
    example="<p>College fees of ₹10 lakh today, 8% education inflation, 15 years away: about ₹31.7 lakh. Then use the <a href=\"/calculators/sip-goal-calculator.html\">SIP goal calculator</a> to find the monthly SIP for that amount.</p>",
    faq=[("What is the inflation rate in India?", "It changes every month. For long-term planning many people assume about 6% for general expenses and higher for education and healthcare."),
         ("Why does inflation matter for investing?", "An investment has to beat inflation after tax just to keep your buying power. Money earning less than inflation loses value even as the balance grows."),
         ("How do I protect savings from inflation?", "Keep near-term money safe and liquid, and put long-term money in assets that have historically beaten inflation over long periods, such as equity.")],
))

C.append(dict(
    slug="cagr-calculator",
    name="CAGR Calculator",
    title="CAGR Calculator: The Real Yearly Return on Your Investment",
    desc="Free CAGR calculator. Enter what you invested, what it is worth now and how many years, to get the compound annual growth rate, and compare it with FD or inflation.",
    answer="CAGR is the steady yearly rate that turns your starting amount into the ending amount. ₹5 lakh that becomes ₹12 lakh in 8 years has grown at a CAGR of about 11.6%, even though the total gain looks like 140%.",
    inputs=[("a", "Amount invested (₹)", 500000), ("b", "Value now (₹)", 1200000), ("y", "Years held", 8)],
    compute=r"""const c=(Math.pow(v('b')/v('a'),1/v('y'))-1)*100;let rows=[],x=v('a');for(let k=1;k<=v('y');k++){x*=1+c/100;rows.push([k,inr(x)]);}
out([['CAGR',c.toFixed(2)+'% a year'],['Total gain',inr(v('b')-v('a'))],['Absolute return',((v('b')/v('a')-1)*100).toFixed(1)+'%']],table(['Year','Value at this CAGR'],rows));""",
    method="<p>CAGR = (value now ÷ amount invested)<sup>1/years</sup> − 1. It applies to a single lumpsum. For SIPs, where money goes in on many dates, the right measure is XIRR, which your statement or CAS shows.</p>",
    example="<p>₹5 lakh grows to ₹12 lakh in 8 years: (12 ÷ 5)<sup>1/8</sup> − 1 = 11.6% a year. Compare that with an FD rate after tax to see what the risk earned you. See <a href=\"/blog/fd-vs-mutual-fund.html\">FD vs mutual fund</a>.</p>",
    faq=[("What is the difference between CAGR and absolute return?", "Absolute return is the total gain as a percentage. CAGR spreads it into an equal yearly rate, so investments held for different periods can be compared."),
         ("Can I use CAGR for SIP returns?", "Not accurately. SIPs invest on many dates, so use XIRR, which is shown on most mutual fund statements."),
         ("What is a good CAGR for mutual funds?", "Compare it with the fund's benchmark and category over the same period, and with inflation. A number on its own doesn't say much.")],
))


def page(c):
    url = f"{SITE}/calculators/{c['slug']}.html"
    j = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    app = {"@context": "https://schema.org", "@type": "WebApplication", "name": c["name"], "url": url,
           "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"},
           "provider": {"@type": "FinancialService", "name": "Real Value", "url": SITE + "/"}}
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Calculators", "item": SITE + "/calculators/"},
        {"@type": "ListItem", "position": 3, "name": c["name"], "item": url}]}
    fields = "\n".join(
        f'      <div><label for="{k}">{lab}</label><input id="{k}" type="number" inputmode="decimal" value="{val}"></div>'
        for k, lab, val in c["inputs"])
    others = "\n".join(f'    <a href="/calculators/{o["slug"]}.html"><b>{o["name"]}</b></a>' for o in C if o is not c)
    faq_html = "\n".join(f"  <h3>{q}</h3>\n  <p>{a}</p>" for q, a in c["faq"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<link rel="icon" href="/favicon.ico" sizes="any"/>
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"/>
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"/>
<meta name="theme-color" content="#1a6645"/>
<title>{c['title']} | Real Value</title>
<meta name="description" content="{c['desc']}"/>
<meta name="robots" content="index, follow, max-image-preview:large"/>
<link rel="canonical" href="{url}"/>
<meta property="og:type" content="website"/>
<meta property="og:title" content="{c['title']}"/>
<meta property="og:description" content="{c['desc']}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{SITE}/photos/og-home.png"/>
<meta name="twitter:card" content="summary_large_image"/>
<script type="application/ld+json">{j(app)}</script>
<script type="application/ld+json">{j(faq)}</script>
<script type="application/ld+json">{j(bc)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/blog/article.css">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <nav class="bc"><a href="/">Real Value</a> › <a href="/calculators/">Calculators</a> › {c['name']}</nav>
  <h1>{c['title']}</h1>
  <div class="answer"><strong>Short answer:</strong> {c['answer']}</div>

  <div class="calc">
    <div class="row">
{fields}
    </div>
    <div class="res" id="res"></div>
  </div>
  <div id="tbl"></div>

  <h2>How it's calculated</h2>
  {c['method']}
  <h2>Worked example</h2>
  {c['example']}

  <h2>Common questions</h2>
{faq_html}

  <div class="cta">
    <div style="font-size:20px;font-weight:700;">Want these numbers worked out for your own money?</div>
    <div style="opacity:.8;margin-top:6px;">Free portfolio review on WhatsApp, for investors anywhere in India and NRIs abroad.</div>
    <a href="https://api.whatsapp.com/send?phone=919662019850&text=Hi%2C+I+used+the+{c['name'].replace(' ', '+')}+on+your+site+and+want+a+free+portfolio+review.">Chat on WhatsApp</a>
  </div>

  <h2>More free calculators</h2>
  <div class="calcs">
{others}
    <a href="/calculator.html"><b>SIP &amp; Lumpsum Calculator</b></a>
  </div>

  <div class="disc">{DISC}</div>
</div>
<script>{JS_LIB}
function out(cards,t){{$('res').innerHTML=cards.map(c=>'<div><small>'+c[0]+'</small><b>'+c[1]+'</b></div>').join('');$('tbl').innerHTML=t;}}
function run(){{{c['compute']}}}
document.querySelectorAll('.calc input').forEach(i=>i.addEventListener('input',run));run();
</script>
<script src="/rv-site.js" defer></script>
</body>
</html>
"""


def hub():
    url = f"{SITE}/calculators/"
    cards = "\n".join(f'    <a href="/calculators/{c["slug"]}.html"><b>{c["name"]}</b>{c["desc"].split(". ")[0]}.</a>' for c in C)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<link rel="icon" href="/favicon.ico" sizes="any"/>
<meta name="theme-color" content="#1a6645"/>
<title>Free Mutual Fund Calculators: SIP, Step-Up, SWP, Retirement, CAGR | Real Value</title>
<meta name="description" content="Free mutual fund and investment calculators for Indian investors and NRIs: SIP, step-up SIP, SIP goal, SWP, retirement, inflation and CAGR. AMFI-registered MFD, ARN 24454."/>
<meta name="robots" content="index, follow"/>
<link rel="canonical" href="{url}"/>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/blog/article.css">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <nav class="bc"><a href="/">Real Value</a> › Calculators</nav>
  <h1>Free Mutual Fund Calculators</h1>
  <p>Plan a SIP, a goal, retirement income or check a return, with the method shown on every page. Built by Real Value, an AMFI-registered Mutual Fund Distributor in Bharuch serving investors across India and NRIs abroad.</p>
  <div class="calcs">
{cards}
    <a href="/calculator.html"><b>SIP &amp; Lumpsum Calculator</b>Monthly SIP or one-time investment, year by year.</a>
  </div>
  <div class="disc">{DISC}</div>
</div>
<script src="/rv-site.js" defer></script>
</body>
</html>
"""


def main():
    OUT.mkdir(exist_ok=True)
    for c in C:
        (OUT / f"{c['slug']}.html").write_text(page(c), encoding="utf-8")
    (OUT / "index.html").write_text(hub(), encoding="utf-8")
    sm_path = ROOT / "sitemap.xml"
    sm = sm_path.read_text(encoding="utf-8")
    for loc in [f"{SITE}/calculators/"] + [f"{SITE}/calculators/{c['slug']}.html" for c in C]:
        if f"<loc>{loc}</loc>" not in sm:
            sm = sm.replace("</urlset>", f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{DATE}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.9</priority>\n  </url>\n</urlset>", 1)
    sm_path.write_text(sm, encoding="utf-8")
    print("built", len(C), "calculators + hub")


if __name__ == "__main__":
    main()
