"""Builds the local + NRI landing pages (the pages that bring clients).

    python3 _generator/pages.py

Each page shares one template (head, schema, map, CTA, disclaimer) and carries
its own copy below. Facts used here are the firm's own published facts (ARN,
address, hours, since-1994, Google rating). Don't add numbers you can't verify.
"""
import json
import pathlib
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://realvalueportfolio.com"
PHONE = "+91-9662019850"
WA = "https://api.whatsapp.com/send?phone=919662019850&text="
RATING = "5.0 on Google from 63 reviews (December 2026)"

# Published, verifiable proof (homepage + Google profile). Shown first on every page:
# AI answers pick firms on proof, and "best" is never claimed (AMFI MFD rules).
PROOF = ["Since 1994", "1,000+ investors", "₹100 Cr+ AUM through NJ India", "★ 5.0 on Google (63 reviews)", "ARN 24454"]

ORG = {
    "@type": "FinancialService",
    "@id": f"{SITE}/#localbusiness",
    "name": "Real Value Portfolio Management & Marketing",
    "image": f"{SITE}/photos/og-home.png",
    "logo": f"{SITE}/photos/logo.png",
    "telephone": PHONE,
    "email": "info@realvalueportfolio.com",
    "priceRange": "Free consultation",
    "foundingDate": "1994",
    "address": {"@type": "PostalAddress", "streetAddress": "702, 7X The Business Hub, College Road",
                "addressLocality": "Bharuch", "addressRegion": "Gujarat", "postalCode": "392001", "addressCountry": "IN"},
    "geo": {"@type": "GeoCoordinates", "latitude": "21.7051", "longitude": "72.9959"},
    "openingHoursSpecification": {"@type": "OpeningHoursSpecification",
                                  "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
                                  "opens": "10:00", "closes": "18:00"},
    "hasMap": "https://maps.google.com/?q=Real+Value+Portfolio+Mgmt+%26+Mkt+Bharuch",
    "sameAs": ["https://www.linkedin.com/in/bhrugu-thakkar"],
}

CSS = """:root{--bg:#FCFCFC;--ink:#232323;--muted:#6b6b6b;--line:#e8e8e8;--green:#1a6645;--dark:#0f0f0f;--soft:#f4f9f6}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font-family:"DM Sans",sans-serif;line-height:1.65;-webkit-font-smoothing:antialiased}
.wrap{max-width:860px;margin:0 auto;padding:40px 24px 24px}
nav.top{font-size:14px;margin-bottom:28px}
nav.top a{color:var(--green);text-decoration:none;font-weight:600}
h1{font-size:clamp(30px,6vw,46px);font-weight:700;letter-spacing:-.02em;line-height:1.1;margin-bottom:14px}
.lede{font-size:19px;color:var(--muted);margin-bottom:24px;max-width:700px}
.facts{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 26px}
.facts span{background:var(--soft);border:1px solid #d6e7dd;color:var(--green);font-weight:600;font-size:13.5px;padding:6px 12px;border-radius:999px}
h2{font-size:26px;font-weight:700;letter-spacing:-.01em;margin:40px 0 12px}
h3{font-size:19px;margin:22px 0 8px}
p{margin-bottom:14px}
a{color:var(--green)}
.card{border:1px solid var(--line);border-radius:16px;padding:24px 26px;margin:22px 0;background:#fff}
.addr{font-size:17px}.addr strong{display:block;font-size:19px;margin-bottom:4px}
ul,ol{margin:0 0 14px 20px}li{margin-bottom:7px}
.steps li{margin-bottom:10px}
.tbl{width:100%;border-collapse:collapse;margin:8px 0 20px;font-size:15px}
.tbl th,.tbl td{border:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
.tbl th{background:var(--soft)}
@media(max-width:520px){.tbl{font-size:13.5px}.tbl th,.tbl td{padding:8px 7px}}
.cta{background:var(--dark);color:#fff;border-radius:20px;padding:32px 30px;text-align:center;margin:36px 0}
.cta h2{color:#fff;margin-top:0}
.cta a{display:inline-block;background:#25D366;color:#0a2e17;font-weight:700;text-decoration:none;padding:14px 28px;border-radius:50px;margin-top:8px}
.faq details{border-bottom:1px solid var(--line);padding:14px 0}
.faq summary{font-weight:600;cursor:pointer;font-size:17px}
.faq details p{margin:10px 0 0}
.mapwrap{border-radius:16px;overflow:hidden;border:1px solid var(--line);margin:22px 0;line-height:0}
.mapwrap iframe{width:100%;height:340px;border:0}
.disc{font-size:12.5px;color:var(--muted);border-top:1px solid var(--line);margin-top:36px;padding:22px 0;line-height:1.7}
.foot{font-size:13px;color:var(--muted);padding:8px 0 40px}"""

DISC = ("<strong>Mutual fund investments are subject to market risks. Read all scheme related documents carefully.</strong> "
        "Real Value Portfolio Management &amp; Marketing is an AMFI-Registered Mutual Fund Distributor (ARN 24454) and NJ India "
        "business partner, not a SEBI-Registered Investment Adviser. We provide mutual fund distribution with incidental guidance, "
        "not guaranteed-return or portfolio-management services. Returns are market-linked and not assured. As a distributor, we "
        "earn commission from asset management companies on the regular plans we transact; you are free to invest in direct plans on your own.")

NAV = ('<nav class="top"><a href="/">← Real Value</a> · <a href="/mutual-fund-distributor-gujarat.html">Gujarat</a> · '
       '<a href="/mutual-fund-distributor-india.html">India</a> · <a href="/mutual-fund-distributor-bharuch.html">Bharuch</a> · '
       '<a href="/mutual-fund-distributor-surat.html">Surat</a> · <a href="/mutual-fund-distributor-vadodara.html">Vadodara</a> · '
       '<a href="/mutual-fund-distributor-ahmedabad.html">Ahmedabad</a> · <a href="/mutual-fund-distributor-mumbai.html">Mumbai</a> · '
       '<a href="/mutual-fund-distributor-delhi.html">Delhi</a> · <a href="/mutual-fund-distributor-bangalore.html">Bengaluru</a> · <a href="/nri-mutual-fund-investment-india.html">NRI</a> · '
       '<a href="/blog.html">Guides</a></nav>')

OFFICE = """<div class="card addr">
    <strong>Real Value Portfolio Management &amp; Marketing</strong>
    702, 7X The Business Hub, College Road, Bharuch, Gujarat 392001<br>
    Phone / WhatsApp: <a href="tel:+919662019850" style="font-weight:600;">+91 96620 19850</a> · Mon–Sat, 10am–6pm<br>
    AMFI Registered Mutual Fund Distributor · ARN 24454 · NJ India Business Partner
  </div>"""

MAP = """<div class="mapwrap">
    <iframe title="Real Value office on Google Maps, College Road, Bharuch" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q=Real%20Value%20Portfolio%20Management%20College%20Road%20Bharuch&output=embed"></iframe>
  </div>"""


def page(p):
    url = f"{SITE}/{p['slug']}.html"
    org = dict(ORG, url=url, areaServed=[{"@type": t, "name": n} for t, n in p["areas"]])
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": p["crumb"], "item": url}]}
    ld = lambda o: '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>"
    faq_html = "\n".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in p["faq"])
    wa = WA + urllib.parse.quote_plus(p["wa"])
    facts = "".join(f"<span>{f}</span>" for f in p.get("facts", PROOF))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<link rel="icon" href="/favicon.ico" sizes="any"/>
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"/>
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"/>
<link rel="manifest" href="/site.webmanifest"/>
<meta name="theme-color" content="#1a6645"/>
<title>{p['title']}</title>
<meta name="description" content="{p['desc']}"/>
<meta name="robots" content="index, follow, max-image-preview:large"/>
<meta name="geo.region" content="IN-GJ"/>
<meta name="geo.placename" content="{p.get('place', 'Bharuch, Gujarat, India')}"/>
<link rel="canonical" href="{url}"/>
<meta property="og:type" content="website"/>
<meta property="og:title" content="{p['og']}"/>
<meta property="og:description" content="{p['desc']}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{SITE}/photos/og-home.png"/>
<meta property="og:image:width" content="1200"/>
<meta property="og:image:height" content="630"/>
<meta name="twitter:card" content="summary_large_image"/>
{ld(dict({"@context": "https://schema.org"}, **org))}
{ld(faq)}
{ld(crumbs)}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>
<body>
<div class="wrap">
  {NAV}

  <h1>{p['h1']}</h1>
  <p class="lede">{p['lede']}</p>
  <div class="facts">{facts}</div>
  <p style="margin:-6px 0 22px;"><a href="{wa}" target="_blank" rel="noopener" data-rv="landing_top" style="display:inline-block;background:#1a6645;color:#fff;font-weight:700;text-decoration:none;padding:12px 22px;border-radius:50px;">Free portfolio review on WhatsApp →</a></p>

  {OFFICE}

{p['body']}

  {MAP}

  <h2>Questions people ask us</h2>
  <div class="faq">
{faq_html}
  </div>

  <div class="cta">
    <h2>Get a free portfolio review</h2>
    <p style="opacity:.85;margin-bottom:6px;">Send us what you hold or what you're planning. We'll show you the overlap, the cost and what to fix. No obligation.</p>
    <a href="{wa}" target="_blank" rel="noopener" data-rv="landing_cta">Message us on WhatsApp →</a>
    <p style="opacity:.75;margin:14px 0 0;font-size:15px;">Prefer to talk? <a href="tel:+919662019850" data-rv="landing_call" style="background:none;color:#fff;padding:0;margin:0;text-decoration:underline;">Call +91 96620 19850</a> · Mon–Sat, 10am–6pm</p>
  </div>

  <p class="foot">Read next: {p['next']}</p>

  <div class="disc">{DISC}</div>
</div>
<script src="/rv-site.js" defer></script>
</body>
</html>
"""


CHECK = """  <table class="tbl">
    <tr><th>Check</th><th>How</th><th>Real Value</th></tr>
    <tr><td>Registration</td><td>Search the ARN on AMFI's “Locate a Mutual Fund Distributor”</td><td>ARN 24454</td></tr>
    <tr><td>Track record</td><td>How long they've been through crashes with clients</td><td>Since 1994: 2000, 2008, 2020</td></tr>
    <tr><td>Scale</td><td>How many families trust them</td><td>1,000+ investors, ₹100 Cr+ AUM held through NJ India</td></tr>
    <tr><td>Reputation</td><td>Google reviews from real clients</td><td>5.0 from 63 reviews</td></tr>
    <tr><td>Honesty about pay</td><td>Ask how they earn</td><td>Commission from fund houses on regular plans. We say so upfront.</td></tr>
  </table>"""

ONLINE = """  <h2>How it works online</h2>
  <ol class="steps">
    <li><strong>A call first.</strong> Video or phone, at a time that suits you. We ask what the money is for before anything else.</li>
    <li><strong>Send what you hold.</strong> A CAS statement or app screenshots over WhatsApp. We review overlap, cost and fit, free.</li>
    <li><strong>KYC and setup online.</strong> KYC, the SIP bank mandate and your online account are all done without a branch visit.</li>
    <li><strong>We stay on it.</strong> Annual reviews, step-ups, and a call when markets fall and everyone wants to sell.</li>
  </ol>"""

PROCESS = """  <h2>How it works</h2>
  <ol class="steps">
    <li><strong>Send us what you hold.</strong> A CAS statement, a screenshot of your app, or just a list. Over WhatsApp, or at our College Road office.</li>
    <li><strong>We review it.</strong> Overlap between funds, cost, how each fund held up in falls, and whether the mix matches what the money is for.</li>
    <li><strong>We talk it through.</strong> In person or on a call: what's fine, what to fix, and a monthly SIP amount tied to your actual goals.</li>
    <li><strong>We stay on it.</strong> Annual reviews, step-ups when your income rises, and a phone call when markets fall and everyone wants to sell.</li>
  </ol>"""

PAGES = [
 {
  "slug": "mutual-fund-distributor-bharuch",
  "crumb": "Mutual Fund Distributor in Bharuch",
  "title": "Mutual Fund Distributor in Bharuch | SIP &amp; Portfolio Review | Real Value (ARN 24454)",
  "og": "Mutual Fund Distributor in Bharuch, Gujarat | Real Value",
  "desc": "AMFI-registered mutual fund distributor on College Road, Bharuch (ARN 24454). Family practice since 1994, NJ India partner, rated 5.0 on Google. SIP planning, portfolio review, retirement and NRI investing. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor in Bharuch",
  "lede": "Real Value is a family mutual fund practice on College Road, Bharuch, running since 1994. Today it is led by Bhrugu Thakkar, a data scientist who came back from San Francisco to run it, alongside Dinesh Thakkar, who built it over three decades.",
  "areas": [("City", "Bharuch"), ("City", "Ankleshwar"), ("City", "Dahej"), ("City", "Vadodara"), ("City", "Surat")],
  "wa": "Hi, I'm in Bharuch and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>What we do for Bharuch families</h2>
  <ul>
    <li><strong>SIP planning.</strong> How much to invest each month for a specific goal, which kind of fund fits it, and a yearly step-up that grows with your salary.</li>
    <li><strong>Portfolio review.</strong> Most people who come to us hold 8 to 15 funds that mostly own the same companies. We show the overlap and the cost, and simplify it.</li>
    <li><strong>Goal planning.</strong> A child's education, a daughter's wedding, a house, retirement. Each goal gets its own amount, timeline and fund mix.</li>
    <li><strong>Lumpsum money.</strong> A bonus, a land sale, a maturing FD or business surplus, deployed in a planned way instead of all on one day.</li>
    <li><strong>NRI families.</strong> Many Bharuch families have children abroad, in the US, UK, Canada, Germany, New Zealand or the UAE. We handle NRI KYC, NRE/NRO investing and repatriation. See <a href="/nri-mutual-fund-investment-india.html">NRI investing</a>.</li>
  </ul>

""" + PROCESS + """

  <h2>Why a distributor, when direct plans are cheaper?</h2>
  <p>Direct plans skip the distributor commission and cost less every year. If you have the time and temperament to pick funds, avoid overlap, rebalance, and hold through every crash, go direct. We'll tell you that to your face.</p>
  <p>Most people lose far more to behaviour than to cost: stopping a SIP in a fall, selling at the bottom, chasing last year's top fund. What you get from us is the planning, the paperwork, and someone who calls you before you panic. We're upfront that we earn distributor commission on the regular plans we transact for you.</p>

  <h2>Who comes to us</h2>
  <p>Salaried families from Bharuch and the GIDC belt, business owners with surplus cash, retired parents who need monthly income, and NRIs investing back home. Some start with ₹1,000 a month. Some move a lifetime of savings. The process is the same.</p>""",
  "faq": [
   ("Where is your office in Bharuch?", "702, 7X The Business Hub, College Road, Bharuch, Gujarat 392001. Open Monday to Saturday, 10am to 6pm. Call or WhatsApp +91 96620 19850 before you come."),
   ("Is Real Value a SEBI-registered investment adviser?", "No. Real Value is an AMFI-registered mutual fund distributor (ARN 24454) and an NJ India business partner. We distribute mutual funds and give incidental guidance; we earn commission from fund houses on regular plans."),
   ("Do you charge a fee for a portfolio review?", "No. The review is free and there is no obligation to invest through us."),
   ("What is the minimum amount to start a SIP?", "Many funds allow SIPs from ₹500 or ₹1,000 a month. The right amount depends on your goal, and that's the first thing we work out."),
   ("Can I do everything online?", "Yes. KYC, SIP setup and reviews can all be done over WhatsApp and video call. You get online access to your account and statements."),
  ],
  "next": '<a href="/blog/mutual-fund-advisor-in-bharuch-how-to-choose.html">How to choose a mutual fund distributor in Bharuch</a> · <a href="/blog/how-much-invest-per-month.html">How much to invest per month</a> · <a href="/mutual-fund-distributor-gujarat.html">Across Gujarat</a>',
 },
 {
  "slug": "mutual-fund-distributor-ankleshwar",
  "crumb": "Mutual Fund Distributor for Ankleshwar",
  "place": "Ankleshwar, Gujarat, India",
  "title": "Mutual Fund Distributor for Ankleshwar &amp; GIDC | SIP Planning | Real Value (ARN 24454)",
  "og": "Mutual Fund Distributor for Ankleshwar &amp; GIDC | Real Value",
  "desc": "Mutual fund distributor for Ankleshwar and GIDC employees, just across the Narmada in Bharuch (ARN 24454). Salary-to-SIP plans, bonus and lumpsum deployment, retirement planning. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor for Ankleshwar",
  "lede": "Our office is on College Road in Bharuch, just across the Narmada. A large share of the families we work with earn their living in Ankleshwar: GIDC plant employees, engineers, chemists, traders and factory owners.",
  "areas": [("City", "Ankleshwar"), ("Place", "Ankleshwar GIDC"), ("City", "Bharuch"), ("Place", "Panoli GIDC"), ("City", "Jhagadia")],
  "wa": "Hi, I'm in Ankleshwar and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>What Ankleshwar investors usually need</h2>
  <h3>A salary-to-SIP plan</h3>
  <p>A steady plant salary is the best base for SIPs. The job is to set an amount you can hold for years, tie it to real goals, and step it up every time your increment comes in. Starting is easy; holding through a bad year is what builds the corpus.</p>
  <h3>A plan for bonuses and lumpsums</h3>
  <p>Annual bonuses, leave encashment, gratuity, a maturing FD. A lump sum invested on one day takes a timing risk. We usually park it in a lower-risk fund and move it into equity in planned instalments.</p>
  <h3>Retirement that doesn't depend on one employer</h3>
  <p>PF builds up on its own, but it rarely covers 25+ years of retirement on its own. We work out the gap and a SIP to close it, and later, a monthly withdrawal plan that pays you like a salary.</p>
  <h3>Business money for traders and unit owners</h3>
  <p>For factory and trading families, the first step is separating business cash from family wealth. Short-term surplus and long-term savings need different funds.</p>

""" + PROCESS + """

  <h2>Meeting us from Ankleshwar</h2>
  <p>Most Ankleshwar clients meet us once at the College Road office in Bharuch and do everything else over WhatsApp and calls. If you can't make the trip, the whole process, including KYC, can be done online.</p>""",
  "faq": [
   ("Do you have an office in Ankleshwar?", "Our office is in Bharuch (702, 7X The Business Hub, College Road). We work with Ankleshwar clients in person at that office and over WhatsApp and video calls."),
   ("I work in Ankleshwar GIDC. How much should I put in a SIP?", "Start from your goals, not a round number. We work out what each goal (education, house, retirement) needs, then set an amount you can keep paying in a bad year, and plan a step-up with each increment."),
   ("What should I do with my bonus?", "If you won't need it for five years or more, it can go to equity in planned instalments over a few months. If you need it sooner, it belongs in lower-risk funds or deposits. We'll map it to your goals."),
   ("Is the review really free?", "Yes. No fee and no obligation to invest through us."),
  ],
  "next": '<a href="/mutual-fund-distributor-bharuch.html">Our Bharuch office</a> · <a href="/blog/sip-vs-lumpsum.html">SIP vs lumpsum</a> · <a href="/blog/how-much-invest-per-month.html">How much to invest per month</a>',
 },
 {
  "slug": "mutual-fund-distributor-vadodara",
  "crumb": "Mutual Fund Distributor for Vadodara",
  "place": "Vadodara, Gujarat, India",
  "title": "Mutual Fund Distributor in Vadodara: SIP &amp; Retirement | Real Value",
  "og": "Mutual Fund Distributor in Vadodara | Real Value",
  "desc": "Mutual fund distributor serving Vadodara families from Bharuch (ARN 24454, since 1994). SIP planning, portfolio review, retirement income and NRI investing, in person or fully online. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor in Vadodara, Served From Bharuch",
  "lede": "Real Value works with Vadodara families from our office in Bharuch: salaried professionals, PSU and private-sector employees, retired parents and business owners. You can meet us in person or do the whole thing online.",
  "areas": [("City", "Vadodara"), ("City", "Bharuch"), ("City", "Anand"), ("City", "Karjan")],
  "wa": "Hi, I'm in Vadodara and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>What we help Vadodara investors with</h2>
  <ul>
    <li><strong>First SIP to a real plan.</strong> Many people start a SIP from an app and stop there. We tie it to goals and a step-up so it actually reaches a number.</li>
    <li><strong>Too many funds.</strong> If you hold eight funds that own the same 50 companies, you have one fund with eight statements. We simplify.</li>
    <li><strong>Retirement income.</strong> For people near or in retirement: a monthly withdrawal plan from mutual funds, set against FD and other options, with tax worked out.</li>
    <li><strong>Children's education.</strong> A separate goal, a separate amount, and a plan to move to safer funds as the admission year gets close.</li>
    <li><strong>Family members abroad.</strong> NRI KYC, NRE/NRO investing and repatriation. See <a href="/nri-mutual-fund-investment-india.html">NRI investing</a>.</li>
  </ul>

""" + PROCESS + """

  <h2>How to check any mutual fund distributor in Vadodara</h2>
  <p>Whoever you choose, these four checks take about ten minutes. Here are our own answers.</p>
  <table class="tbl">
    <tr><th>Check</th><th>How</th><th>Real Value</th></tr>
    <tr><td>Registration</td><td>Search the ARN on AMFI's “Locate a Mutual Fund Distributor”</td><td>ARN 24454</td></tr>
    <tr><td>Track record</td><td>Ask which market crashes they have been through with clients</td><td>Since 1994: 2000, 2008, 2020</td></tr>
    <tr><td>How they're paid</td><td>Ask directly</td><td>Commission from fund houses on regular plans</td></tr>
    <tr><td>Where they sit</td><td>Ask who you'll meet, and where</td><td>Bharuch office; Vadodara clients by call, WhatsApp or a visit</td></tr>
  </table>
  <p>To see how firms across the state compare on AMFI's data, read <a href="/mutual-fund-distributors-gujarat-compared.html">mutual fund distributors in Gujarat compared</a>.</p>

  <h2>Working with us from Vadodara</h2>
  <p>Our office is in Bharuch, on the way between Vadodara and Surat. Most Vadodara clients do the first meeting on a video call and the rest over WhatsApp. If you'd rather sit across a table, come to College Road.</p>""",
  "faq": [
   ("Do you have an office in Vadodara?", "No. Our office is in Bharuch. We work with Vadodara clients over video call and WhatsApp, and in person at the Bharuch office."),
   ("Can I move my existing funds to you?", "You can change the distributor on your existing regular-plan investments. We'll first review what you hold and tell you if anything should change at all."),
   ("I'm retiring soon. Can mutual funds give me a monthly income?", "A systematic withdrawal plan (SWP) can pay you a fixed amount every month from a mutual fund. Whether it suits you depends on your corpus, other income and risk. We compare it with FDs and other options for your case."),
   ("Is the review free?", "Yes, no fee and no obligation."),
  ],
  "next": '<a href="/blog/vadodara-salaried-families-1-crore-corpus-75000-salary.html">₹1 crore on a ₹75,000 salary in Vadodara</a> · <a href="/mutual-fund-distributor-bharuch.html">Our Bharuch office</a> · <a href="/blog/how-to-never-run-out-of-money-in-retirement.html">Making retirement money last</a> · <a href="/mutual-fund-distributor-gujarat.html">Across Gujarat</a>',
 },
 {
  "slug": "mutual-fund-distributor-surat",
  "crumb": "Mutual Fund Distributor for Surat",
  "place": "Surat, Gujarat, India",
  "title": "Mutual Fund Distributor in Surat: Business Surplus &amp; SIP | Real Value",
  "og": "Mutual Fund Distributor in Surat | Real Value",
  "desc": "Mutual fund distributor serving Surat business families and professionals from Bharuch (ARN 24454, since 1994). Business surplus, SIPs, family wealth and NRI investing. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor in Surat, Served From Bharuch",
  "lede": "Surat runs on business: textiles, diamonds, trading, manufacturing. Real Value works with Surat families from our Bharuch office, mostly on two questions: where should business surplus sit, and how do we build family wealth outside the business?",
  "areas": [("City", "Surat"), ("City", "Bharuch"), ("City", "Navsari"), ("City", "Kim")],
  "wa": "Hi, I'm in Surat and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>What Surat investors usually need</h2>
  <h3>Somewhere sensible for business surplus</h3>
  <p>Cash that the business will need in 3 to 12 months shouldn't sit idle in a current account, and it shouldn't sit in equity either. There are fund categories built for short holding periods; the choice depends on when you'll need the money and how you're taxed.</p>
  <h3>Family wealth outside the business</h3>
  <p>When every rupee is reinvested in the business, the family's future depends on one business. A regular SIP into a diversified portfolio builds a second pillar that doesn't move with your industry's cycle.</p>
  <h3>Gold, property and mutual funds</h3>
  <p>Many Surat families hold most of their wealth in gold and property. We don't tell you to sell them. We show how much of your wealth sits where, and what a planned mutual fund allocation adds.</p>
  <h3>Children abroad</h3>
  <p>For families with children studying or working overseas, we plan education money in two currencies and handle NRI investing once they move. See <a href="/nri-mutual-fund-investment-india.html">NRI investing</a>.</p>

""" + PROCESS + """

  <h2>How to check any mutual fund distributor in Surat</h2>
  <p>Whoever you choose, these four checks take about ten minutes. Here are our own answers.</p>
  <table class="tbl">
    <tr><th>Check</th><th>How</th><th>Real Value</th></tr>
    <tr><td>Registration</td><td>Search the ARN on AMFI's “Locate a Mutual Fund Distributor”</td><td>ARN 24454</td></tr>
    <tr><td>Track record</td><td>Ask which market crashes they have been through with clients</td><td>Since 1994: 2000, 2008, 2020</td></tr>
    <tr><td>How they're paid</td><td>Ask directly</td><td>Commission from fund houses on regular plans</td></tr>
    <tr><td>Where they sit</td><td>Ask who you'll meet, and where</td><td>Bharuch office; Surat clients by call, WhatsApp or a visit</td></tr>
  </table>
  <p>To see how firms across the state compare on AMFI's data, read <a href="/mutual-fund-distributors-gujarat-compared.html">mutual fund distributors in Gujarat compared</a>.</p>

  <h2>Working with us from Surat</h2>
  <p>Our office is in Bharuch. Surat clients usually do the first conversation on a call, share statements on WhatsApp, and visit College Road if they want to meet in person.</p>""",
  "faq": [
   ("Do you have an office in Surat?", "No. Our office is in Bharuch. We work with Surat clients over calls and WhatsApp, and in person at the Bharuch office."),
   ("Where should I park business money for a few months?", "Short-horizon money belongs in low-risk fund categories or deposits, not equity. The right choice depends on how long you'll park it and your tax situation; we'll compare options for your case."),
   ("Should I invest in gold or mutual funds?", "Both can have a place. We look at how much of your wealth is already in gold and property before suggesting anything, and we don't recommend specific schemes on this page."),
   ("Is the review free?", "Yes, no fee and no obligation."),
  ],
  "next": '<a href="/blog/surat-business-owners-park-surplus-cash-3-to-12-months.html">Where Surat businesses can park surplus cash</a> · <a href="/mutual-fund-distributor-bharuch.html">Our Bharuch office</a> · <a href="/blog/hni-wealth-management-gujarat.html">Wealth management in Gujarat</a> · <a href="/mutual-fund-distributor-gujarat.html">Across Gujarat</a>',
 },
 {
  "slug": "mutual-fund-distributor-gujarat",
  "crumb": "Mutual Fund Distributor in Gujarat",
  "place": "Gujarat, India",
  "title": "Mutual Fund Distributor in Gujarat | Since 1994, 1,000+ Investors | Real Value",
  "og": "Mutual Fund Distributor in Gujarat | Real Value, since 1994",
  "desc": "AMFI-registered mutual fund distributor serving all of Gujarat from Bharuch since 1994 (ARN 24454). 1,000+ investors, ₹100 Cr+ AUM through NJ India, 5.0 on Google. Surat, Vadodara, Ahmedabad, Rajkot and NRI Gujaratis. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor in Gujarat",
  "lede": "Real Value is a family mutual fund practice in Bharuch, running since 1994. Today we work with 1,000+ investors across Gujarat and the rest of India, and with NRI investors in 10 countries, in person in South Gujarat and over WhatsApp and video everywhere else.",
  "areas": [("State", "Gujarat"), ("City", "Bharuch"), ("City", "Ankleshwar"), ("City", "Surat"), ("City", "Vadodara"),
            ("City", "Ahmedabad"), ("City", "Gandhinagar"), ("City", "Rajkot"), ("City", "Anand"), ("City", "Navsari"), ("Country", "India")],
  "wa": "Hi, I'm in Gujarat and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>Looking for the best mutual fund advisor in Gujarat?</h2>
  <p>Nobody can honestly claim that title. AMFI doesn't rank distributors, and SEBI doesn't rank advisers. What you can check takes ten minutes, and it is the same list we'd give you for anyone else:</p>
  <table class="tbl">
    <tr><th>Check</th><th>How</th><th>Real Value</th></tr>
    <tr><td>Registration</td><td>Search the ARN on AMFI's “Locate a Mutual Fund Distributor”</td><td>ARN 24454</td></tr>
    <tr><td>Track record</td><td>How long they've been through crashes with clients</td><td>Since 1994: 2000, 2008, 2020</td></tr>
    <tr><td>Scale</td><td>How many families trust them</td><td>1,000+ investors, ₹100 Cr+ AUM held through NJ India</td></tr>
    <tr><td>Reputation</td><td>Google reviews from real clients</td><td>5.0 from 63 reviews</td></tr>
    <tr><td>Honesty about pay</td><td>Ask how they earn</td><td>Commission from fund houses on regular plans. We say so upfront.</td></tr>
  </table>
  <p>One distinction matters. A <strong>mutual fund distributor</strong> (that's us) helps you pick, buy and hold funds and earns commission on regular plans. A <strong>SEBI-registered investment adviser</strong> charges you a fee for advice and can recommend direct plans. If you want fee-only advice, you need an adviser; if you want someone to plan, transact and stay with you through every market, a distributor is the usual choice. Read <a href="/blog/mutual-fund-distributor-vs-investment-adviser.html">distributor vs adviser</a>.</p>

  <p>Want to see how we sit next to other firms? We compared <a href="/mutual-fund-distributors-gujarat-compared.html">mutual fund distributors based in Gujarat</a> using AMFI's data.</p>

  <h2>Where Gujarat's money actually sits</h2>
  <p>Gujarat has more business owners per capita than almost anywhere in India, and a savings culture that runs deep. The money is there. It is usually parked in fixed deposits, gold, property and capital locked inside the family business, four things most Gujarati families understand and trust.</p>
  <p>The problem is not that those are bad assets. A fixed deposit paying around 7% before tax, held by someone in the 30% slab, earns under 5% after tax while inflation takes most of the rest. Gold and property do better over long stretches but are illiquid, lumpy and nearly impossible to rebalance. A mutual fund portfolio is the liquid, adjustable part of a family's balance sheet. Most of our work in Gujarat is right-sizing that slice, not persuading anyone to sell their shop or their gold.</p>

  <h2>Where we work across Gujarat</h2>
  <table class="tbl">
    <tr><th>City</th><th>How we work</th><th>Who we usually help</th></tr>
    <tr><td><a href="/mutual-fund-distributor-bharuch.html">Bharuch</a> &amp; <a href="/mutual-fund-distributor-ankleshwar.html">Ankleshwar</a></td><td>In person at our College Road office</td><td>GIDC salaried families, business owners, retired parents</td></tr>
    <tr><td><a href="/mutual-fund-distributor-surat.html">Surat</a> &amp; <a href="/mutual-fund-distributor-vadodara.html">Vadodara</a></td><td>In person on scheduled visits, online in between</td><td>Textile, diamond and chemical-sector families</td></tr>
    <tr><td><a href="/mutual-fund-distributor-ahmedabad.html">Ahmedabad &amp; Gandhinagar</a></td><td>Online, over WhatsApp and video</td><td>Salaried professionals, founders, HNI family portfolios</td></tr>
    <tr><td><a href="/mutual-fund-distributor-rajkot.html">Rajkot &amp; Saurashtra</a></td><td>Online, over WhatsApp and video</td><td>Business families with capital concentrated in the firm</td></tr>
  </table>
  <p>KYC, onboarding, SIP registration and every transaction can be done online, so where you live in Gujarat doesn't change what you get.</p>

  <h2>Beyond Gujarat</h2>
  <p>Our 1,000+ investors are spread across India, and we work with NRI investors in 10 countries: the US, UK, Canada, Germany, Poland, New Zealand, Australia, the UAE, Nigeria and South Africa. In India, our investors live in Gujarat, Maharashtra, Karnataka, Delhi, Rajasthan, Uttar Pradesh and Goa. Nothing in the process needs an office visit. See <a href="/mutual-fund-distributor-india.html">investing with us from anywhere in India</a>. See <a href="/nri-mutual-fund-investment-india.html">NRI investing</a>.</p>

""" + PROCESS,
  "faq": [
   ("Who is the best mutual fund advisor in Gujarat?", "No one can honestly claim to be the best: AMFI does not rank distributors and SEBI does not rank advisers. Check what you can verify: a valid ARN or SEBI registration, years in practice, number of investors, Google reviews, and whether they are upfront about how they are paid. Real Value is an AMFI-registered mutual fund distributor (ARN 24454), not a SEBI-registered adviser, operating since 1994 with 1,000+ investors and ₹100 Cr+ AUM held through NJ India, rated 5.0 on Google from 63 reviews."),
   ("Can I invest through you from anywhere in Gujarat?", "Yes. KYC, onboarding, SIPs and transactions are fully online, so investors in Ahmedabad, Rajkot, Gandhinagar or anywhere else in Gujarat work with us over WhatsApp and video. Our office is in Bharuch for in-person meetings."),
   ("Do you only work with Gujarat investors?", "No. We work with 1,000+ investors across India and with NRI investors in 10 countries. The process is the same wherever you live."),
   ("Can NRI Gujaratis invest in Indian mutual funds?", "Yes, through an NRE or NRO account with completed NRI KYC. TDS applies at redemption, and US and Canada residents can invest only with fund houses that accept them."),
   ("Is the portfolio review free?", "Yes. No fee and no obligation to invest through us."),
  ],
  "next": '<a href="/blog/mutual-fund-distributor-vs-investment-adviser.html">Distributor vs adviser</a> · <a href="/blog/hni-wealth-management-gujarat.html">Wealth management in Gujarat</a> · <a href="/blog/best-sip-plans-for-gujarat-investors.html">SIP planning for Gujarat investors</a>',
 },
 {
  "slug": "mutual-fund-distributor-ahmedabad",
  "crumb": "Mutual Fund Distributor for Ahmedabad",
  "place": "Ahmedabad, Gujarat, India",
  "title": "Mutual Fund Distributor for Ahmedabad &amp; Gandhinagar | Real Value (ARN 24454)",
  "og": "Mutual Fund Distributor for Ahmedabad &amp; Gandhinagar | Real Value",
  "desc": "Mutual fund distributor for Ahmedabad and Gandhinagar investors, fully online (ARN 24454, since 1994). SIPs, portfolio review, founder and HNI family portfolios, GIFT City professionals. 1,000+ investors. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor for Ahmedabad &amp; Gandhinagar",
  "lede": "Real Value works with Ahmedabad and Gandhinagar investors online: salaried professionals, founders and business families, and people working in GIFT City. Our office is in Bharuch; everything else happens over WhatsApp and video.",
  "areas": [("City", "Ahmedabad"), ("City", "Gandhinagar"), ("Place", "GIFT City"), ("State", "Gujarat")],
  "wa": "Hi, I'm in Ahmedabad and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>What Ahmedabad investors usually need</h2>
  <h3>App SIPs that never became a plan</h3>
  <p>Plenty of Ahmedabad investors already invest, often through several SIPs started from apps over the years. The job is to tie them to real goals, cut the overlap, and set a step-up so the total actually reaches a number.</p>
  <h3>Founders and business families</h3>
  <p>When most of a family's wealth sits inside the company, a bad year for the business is a bad year for everything. A separate, diversified portfolio builds a second pillar that doesn't move with your industry.</p>
  <h3>HNI family portfolios</h3>
  <p>Several generations, several PANs, funds bought through different people. We consolidate what the family holds into one view, then plan who holds what for tax and for the next generation.</p>
  <h3>Gandhinagar and GIFT City</h3>
  <p>Government employees with pensions or NPS, and GIFT City professionals with fast-rising salaries, need different plans: one is about the gap between pension and expenses, the other about putting each increment to work.</p>

""" + PROCESS + """

  <h2>Working with us from Ahmedabad</h2>
  <p>We don't have an Ahmedabad office, and we don't pretend to. The first conversation is a video call; statements come over WhatsApp; KYC and SIPs are done online. If you're ever in Bharuch, the College Road office is open Monday to Saturday.</p>""",
  "faq": [
   ("Do you have an office in Ahmedabad?", "No. Our office is in Bharuch. We work with Ahmedabad and Gandhinagar investors over video call and WhatsApp, and KYC and investing are done online."),
   ("How do I choose a mutual fund distributor in Ahmedabad?", "Check the ARN on AMFI's distributor search, how long they have practised, how many investors they serve, their Google reviews, and whether they explain how they are paid. Real Value: ARN 24454, since 1994, 1,000+ investors, 5.0 on Google."),
   ("I already have SIPs on an app. Can you review them?", "Yes. Send a CAS statement or a screenshot. We show the overlap, the cost and whether the SIPs match your goals. The review is free."),
   ("Is the review free?", "Yes, no fee and no obligation."),
  ],
  "next": '<a href="/mutual-fund-distributor-gujarat.html">Across Gujarat</a> · <a href="/blog/hni-wealth-management-gujarat.html">HNI wealth management in Gujarat</a> · <a href="/blog/how-much-invest-per-month.html">How much to invest per month</a>',
 },
 {
  "slug": "mutual-fund-distributor-rajkot",
  "crumb": "Mutual Fund Distributor for Rajkot",
  "place": "Rajkot, Gujarat, India",
  "title": "Mutual Fund Distributor for Rajkot &amp; Saurashtra | Real Value (ARN 24454)",
  "og": "Mutual Fund Distributor for Rajkot &amp; Saurashtra | Real Value",
  "desc": "Mutual fund distributor for Rajkot and Saurashtra business families, fully online (ARN 24454, since 1994). Business surplus, family wealth outside the firm, SIPs and retirement. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor for Rajkot &amp; Saurashtra",
  "lede": "Rajkot and Saurashtra run on family businesses: engineering, auto parts, castings, trading. Real Value works with these families online from Bharuch, mostly on one question: how do we build wealth that doesn't depend entirely on the firm?",
  "areas": [("City", "Rajkot"), ("City", "Jamnagar"), ("City", "Morbi"), ("City", "Bhavnagar"), ("State", "Gujarat")],
  "wa": "Hi, I'm in Rajkot and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>What Rajkot investors usually need</h2>
  <h3>Wealth outside the business</h3>
  <p>When every rupee goes back into the unit, the family's future rides on one business and one industry cycle. A steady SIP into a diversified portfolio builds a second pillar the business can't take down with it.</p>
  <h3>Business surplus that sits idle</h3>
  <p>Money the business will need in a few months shouldn't sit in a current account, and it shouldn't sit in equity. Short-horizon fund categories exist for exactly this; the right one depends on when you'll need it and how you're taxed.</p>
  <h3>Gold, land and mutual funds</h3>
  <p>Most Saurashtra families hold gold and land. We don't ask you to sell either. We show how much of your wealth sits where, and what a planned mutual fund allocation adds.</p>
  <h3>The next generation</h3>
  <p>Children studying in Ahmedabad, Pune or abroad, and a business that may or may not pass to them. Education money and succession both need planning years ahead.</p>

""" + PROCESS + """

  <h2>Working with us from Rajkot</h2>
  <p>We don't have a Rajkot office. Rajkot clients work with us over calls and WhatsApp, with KYC and transactions done online.</p>""",
  "faq": [
   ("Do you have an office in Rajkot?", "No. Our office is in Bharuch. We work with Rajkot and Saurashtra investors over calls, video and WhatsApp; KYC and investing are done online."),
   ("Where should I park business money for a few months?", "Short-horizon money belongs in low-risk fund categories or deposits, not equity. The right choice depends on how long you'll park it and your tax situation; we'll compare options for your case."),
   ("Is the review free?", "Yes, no fee and no obligation."),
  ],
  "next": '<a href="/mutual-fund-distributor-gujarat.html">Across Gujarat</a> · <a href="/mutual-fund-distributor-surat.html">Surat business families</a> · <a href="/blog/hni-wealth-management-gujarat.html">Wealth management in Gujarat</a>',
 },
 {
  "slug": "mutual-fund-distributor-india",
  "crumb": "Mutual Fund Distributor Across India",
  "place": "India",
  "title": "Online Mutual Fund Distributor Across India | Since 1994, 1,000+ Investors | Real Value",
  "og": "Mutual Fund Distributor for Investors Across India | Real Value",
  "desc": "AMFI-registered mutual fund distributor working online with investors across India since 1994 (ARN 24454): Gujarat, Maharashtra, Karnataka, Delhi, Rajasthan, UP, Goa. 1,000+ investors, ₹100 Cr+ AUM through NJ India. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor for Investors Across India",
  "lede": "Real Value is a family mutual fund practice in Bharuch, Gujarat, running since 1994. Our 1,000+ investors live across Gujarat, Maharashtra, Karnataka, Delhi, Rajasthan, Uttar Pradesh and Goa, and abroad in the US, UK, Canada, Germany, Poland, New Zealand, Australia, the UAE, Nigeria and South Africa. Apart from visiting our office, everything happens online.",
  "areas": [("Country", "India"), ("State", "Gujarat"), ("State", "Maharashtra"), ("State", "Karnataka"), ("State", "Delhi"), ("State", "Rajasthan"), ("State", "Uttar Pradesh"), ("State", "Goa")],
  "wa": "Hi, I'd like a free mutual fund portfolio review.",
  "body": """  <h2>Looking for the best mutual fund advisor in India?</h2>
  <p>Nobody can honestly claim that title. AMFI doesn't rank distributors and SEBI doesn't rank advisers, and anyone calling themselves the best is telling you about their marketing. Here is what you can actually check, in about ten minutes:</p>
""" + CHECK + """
  <p>One distinction matters. A <strong>mutual fund distributor</strong> (that's us) helps you choose, buy and hold funds and earns commission on regular plans. A <strong>SEBI-registered investment adviser</strong> charges a fee and can recommend direct plans. Read <a href="/blog/mutual-fund-distributor-vs-investment-adviser.html">distributor vs adviser</a>.</p>

  <h2>Where our investors are</h2>
  <table class="tbl">
    <tr><th>State</th><th>How we work</th></tr>
    <tr><td><a href="/mutual-fund-distributor-gujarat.html">Gujarat</a></td><td>In person at our Bharuch office for South Gujarat; online everywhere else</td></tr>
    <tr><td>Maharashtra: <a href="/mutual-fund-distributor-mumbai.html">Mumbai &amp; Pune</a></td><td>Online, over WhatsApp and video</td></tr>
    <tr><td><a href="/mutual-fund-distributor-delhi.html">Delhi NCR</a></td><td>Online, over WhatsApp and video</td></tr>
    <tr><td>Karnataka: <a href="/mutual-fund-distributor-bangalore.html">Bengaluru</a></td><td>Online, over WhatsApp and video</td></tr>
    <tr><td>Rajasthan</td><td>Online, over WhatsApp and video</td></tr>
    <tr><td>Uttar Pradesh</td><td>Online, over WhatsApp and video</td></tr>
    <tr><td>Goa</td><td>Online, over WhatsApp and video</td></tr>
  </table>

  <h2>Why investors outside Gujarat use a Bharuch practice</h2>
  <ul>
    <li><strong>One person who knows your whole picture.</strong> Not a call centre and not an app. The same family has run this practice for three decades.</li>
    <li><strong>Behaviour over products.</strong> Most investors lose more to stopping SIPs in a fall than to fund choice. Our job is to keep the plan on track when markets don't.</li>
    <li><strong>Families split across cities and countries.</strong> Parents in Gujarat, children in Mumbai or abroad: we plan the family's money together.</li>
  </ul>

""" + ONLINE + """

  <h2>Investing from abroad</h2>
  <p>NRI investors work with us from the <a href="/nri-mutual-funds-usa.html">USA</a>, <a href="/nri-mutual-funds-uk.html">UK</a>, <a href="/nri-mutual-funds-canada.html">Canada</a>, <a href="/nri-mutual-funds-germany.html">Germany</a>, <a href="/nri-mutual-funds-poland.html">Poland</a>, <a href="/nri-mutual-funds-new-zealand.html">New Zealand</a>, <a href="/nri-mutual-funds-australia.html">Australia</a>, the <a href="/nri-mutual-funds-uae.html">UAE</a>, <a href="/nri-mutual-funds-nigeria.html">Nigeria</a> and <a href="/nri-mutual-funds-south-africa.html">South Africa</a>. See <a href="/nri-mutual-fund-investment-india.html">NRI investing</a>.</p>""",
  "faq": [
   ("Who is the best mutual fund advisor in India?", "No one can honestly claim to be the best: AMFI does not rank distributors and SEBI does not rank advisers. Check what you can verify: registration, years in practice, number of investors, reviews, and whether they are upfront about how they are paid. Real Value is an AMFI-registered mutual fund distributor (ARN 24454), not a SEBI-registered adviser, operating since 1994 with 1,000+ investors and ₹100 Cr+ AUM held through NJ India, rated 5.0 on Google from 63 reviews."),
   ("Can I invest through you if I don't live in Gujarat?", "Yes. Our investors live in Gujarat, Maharashtra, Karnataka, Delhi, Rajasthan, Uttar Pradesh and Goa. KYC, SIP setup and reviews are all done online."),
   ("Do I ever need to visit Bharuch?", "No. You're welcome at our College Road office, but nothing in the process requires a visit."),
   ("Is the portfolio review free?", "Yes. No fee and no obligation to invest through us."),
  ],
  "next": '<a href="/mutual-fund-distributor-gujarat.html">Across Gujarat</a> · <a href="/nri-mutual-fund-investment-india.html">NRI investing</a> · <a href="/blog/how-much-invest-per-month.html">How much to invest per month</a>',
 },
 {
  "slug": "mutual-fund-distributor-mumbai",
  "crumb": "Mutual Fund Distributor for Mumbai & Pune",
  "place": "Mumbai, Maharashtra, India",
  "title": "Mutual Fund Distributor for Mumbai &amp; Pune | Online, Since 1994 | Real Value (ARN 24454)",
  "og": "Mutual Fund Distributor for Mumbai &amp; Pune | Real Value",
  "desc": "Mutual fund distributor working online with Mumbai and Pune investors (ARN 24454, since 1994). SIP plans next to EMIs, ESOP and RSU concentration, portfolio clean-ups. 1,000+ investors. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor for Mumbai &amp; Pune",
  "lede": "Real Value works online with investors in Mumbai and Pune from our office in Bharuch, Gujarat. Same process, same people, over WhatsApp and video.",
  "areas": [("City", "Mumbai"), ("City", "Pune"), ("City", "Thane"), ("City", "Navi Mumbai"), ("State", "Maharashtra")],
  "wa": "Hi, I'm in Mumbai/Pune and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>What Mumbai and Pune investors usually need</h2>
  <h3>SIPs that survive a home loan</h3>
  <p>A big EMI is the norm in both cities, and it's the first thing that kills a SIP. We size the SIP against your EMI and fixed costs, so it's an amount you can keep paying in your worst month, then step it up as the loan shrinks and the salary grows.</p>
  <h3>Too much in your employer's stock</h3>
  <p>ESOPs and RSUs can quietly become most of your net worth. We look at how much rides on one company, and plan a diversified portfolio next to it.</p>
  <h3>Five apps, twelve funds</h3>
  <p>Funds bought on different apps over the years usually own the same companies. A consolidated statement shows the overlap; then we simplify.</p>
  <h3>Parents elsewhere, money everywhere</h3>
  <p>Many families have parents in Gujarat or elsewhere and children abroad. We plan the family's money together, across cities and countries.</p>

""" + ONLINE + """

  <h2>Working with us from Mumbai or Pune</h2>
  <p>We don't have an office in Maharashtra, and we don't pretend to. Our office is in Bharuch, on the Mumbai–Ahmedabad rail line, if you'd ever like to meet. Nothing needs a visit.</p>""",
  "faq": [
   ("Do you have an office in Mumbai or Pune?", "No. Our office is in Bharuch, Gujarat. We work with Mumbai and Pune investors over video, phone and WhatsApp; KYC and SIPs are done online."),
   ("How much SIP can I afford with a home loan?", "Start from what's left after EMI and fixed costs in a bad month, not a good one. Set a SIP you can always pay, then step it up with each increment. We work this out with you in the free review."),
   ("Is the review free?", "Yes, no fee and no obligation."),
  ],
  "next": '<a href="/mutual-fund-distributor-india.html">Investors across India</a> · <a href="/blog/step-up-top-up-sip.html">Step-up SIPs</a> · <a href="/blog/how-much-invest-per-month.html">How much to invest per month</a>',
 },
 {
  "slug": "mutual-fund-distributor-delhi",
  "crumb": "Mutual Fund Distributor for Delhi NCR",
  "place": "Delhi, India",
  "title": "Mutual Fund Distributor for Delhi NCR | Online, Since 1994 | Real Value (ARN 24454)",
  "og": "Mutual Fund Distributor for Delhi NCR | Real Value",
  "desc": "Mutual fund distributor working online with Delhi, Gurugram and Noida investors (ARN 24454, since 1994). SIPs, retirement income, property-heavy family wealth. 1,000+ investors. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor for Delhi NCR",
  "lede": "Real Value works online with investors in Delhi, Gurugram, Noida and the rest of NCR from our office in Bharuch, Gujarat. The whole process runs over WhatsApp and video.",
  "areas": [("City", "New Delhi"), ("City", "Gurugram"), ("City", "Noida"), ("City", "Ghaziabad"), ("City", "Faridabad"), ("State", "Delhi")],
  "wa": "Hi, I'm in Delhi NCR and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>What Delhi NCR investors usually need</h2>
  <h3>Wealth that isn't all property</h3>
  <p>A lot of NCR family wealth sits in flats and plots. Property is hard to sell in parts and impossible to rebalance. A mutual fund portfolio is the liquid slice you can actually adjust when a goal moves.</p>
  <h3>Corporate salaries in Gurugram and Noida</h3>
  <p>Fast-rising pay, bonuses and job switches. The plan: a SIP sized for a bad month, a step-up with every hike, and a rule for what happens to each bonus.</p>
  <h3>Government and PSU employees</h3>
  <p>A pension or NPS covers part of retirement. We work out the gap between that and your expenses, and how much to invest to close it.</p>
  <h3>Retirement income</h3>
  <p>For people near or in retirement: a monthly withdrawal plan from mutual funds, compared honestly with FDs and other options, with tax worked out.</p>

""" + ONLINE + """

  <h2>Working with us from Delhi</h2>
  <p>We don't have an office in Delhi. Our office is in Bharuch, Gujarat, and Delhi investors work with us entirely online.</p>""",
  "faq": [
   ("Do you have an office in Delhi?", "No. Our office is in Bharuch, Gujarat. We work with Delhi NCR investors over video, phone and WhatsApp; KYC and SIPs are done online."),
   ("I'm retiring soon. Can mutual funds pay me monthly?", "A systematic withdrawal plan (SWP) can pay a fixed amount each month. Whether it suits you depends on your corpus, other income and risk; we compare it with FDs for your case."),
   ("Is the review free?", "Yes, no fee and no obligation."),
  ],
  "next": '<a href="/mutual-fund-distributor-india.html">Investors across India</a> · <a href="/blog/swp-monthly-income.html">SWP for monthly income</a> · <a href="/blog/how-to-never-run-out-of-money-in-retirement.html">Making retirement money last</a>',
 },
 {
  "slug": "mutual-fund-distributor-bangalore",
  "crumb": "Mutual Fund Distributor for Bengaluru",
  "place": "Bengaluru, Karnataka, India",
  "title": "Mutual Fund Distributor for Bengaluru | Online, Since 1994 | Real Value (ARN 24454)",
  "og": "Mutual Fund Distributor for Bengaluru | Real Value",
  "desc": "Mutual fund distributor working online with Bengaluru investors (ARN 24454, since 1994). SIPs for tech salaries, RSU and ESOP concentration, variable pay, portfolio clean-ups. 1,000+ investors. Free review on WhatsApp.",
  "h1": "Mutual Fund Distributor for Bengaluru",
  "lede": "Real Value works online with investors in Bengaluru from our office in Bharuch, Gujarat. The whole process runs over WhatsApp and video.",
  "areas": [("City", "Bengaluru"), ("State", "Karnataka")],
  "wa": "Hi, I'm in Bengaluru and I'd like a free mutual fund portfolio review.",
  "body": """  <h2>What Bengaluru investors usually need</h2>
  <h3>RSUs in a US parent company</h3>
  <p>Many tech employees get stock in a foreign parent company. That's one company and one currency carrying a big share of your wealth. Foreign shares also have to be reported in Schedule FA of your income tax return. We plan the Indian mutual fund side so the whole picture is balanced.</p>
  <h3>Salary with a big variable part</h3>
  <p>Base pay covers the SIP; bonuses and joining payouts need a rule. We set the SIP on fixed pay you can count on, and decide in advance where each bonus goes.</p>
  <h3>Rent now, a house later</h3>
  <p>Buying in Bengaluru is often a five-to-seven-year goal. Money for that needs a different mix than retirement money, and we keep the two apart.</p>
  <h3>Too many funds from too many apps</h3>
  <p>A consolidated statement shows the overlap across apps; then we cut it down to what you actually need.</p>

""" + ONLINE + """

  <h2>Working with us from Bengaluru</h2>
  <p>We don't have an office in Karnataka. Our office is in Bharuch, Gujarat, and Bengaluru investors work with us entirely online.</p>""",
  "faq": [
   ("Do you have an office in Bengaluru?", "No. Our office is in Bharuch, Gujarat. We work with Bengaluru investors over video, phone and WhatsApp; KYC and SIPs are done online."),
   ("Do I need to report RSUs of a foreign company in my ITR?", "Yes. Residents holding foreign shares, including RSUs, generally report them in Schedule FA of the income tax return. Confirm the details with your CA."),
   ("Is the review free?", "Yes, no fee and no obligation."),
  ],
  "next": '<a href="/mutual-fund-distributor-india.html">Investors across India</a> · <a href="/blog/step-up-top-up-sip.html">Step-up SIPs</a> · <a href="/blog/how-much-invest-per-month.html">How much to invest per month</a>',
 },
 {
  "slug": "nri-mutual-fund-investment-india",
  "crumb": "NRI Mutual Fund Investment in India",
  "title": "NRI Mutual Fund Investment in India | For Gujarati NRIs in the US, UK, Canada | Real Value",
  "og": "NRI Mutual Fund Investment in India | Real Value",
  "desc": "How NRIs invest in Indian mutual funds: NRI KYC, NRE vs NRO, US and Canada restrictions, TDS and repatriation. Real Value, AMFI-registered distributor in Bharuch, Gujarat (ARN 24454). Free review on WhatsApp.",
  "h1": "Investing in Indian Mutual Funds as an NRI",
  "lede": "Many of the families we work with in Bharuch have a son or daughter abroad: our NRI investors live in the US, UK, Canada, Germany, Poland, New Zealand, Australia, the UAE, Nigeria and South Africa. We help NRIs invest back home: the KYC, the bank accounts, which fund houses accept you, tax at source, and getting the money out again.",
  "areas": [("Country", "India"), ("Country", "United States"), ("Country", "United Kingdom"), ("Country", "Canada"), ("Country", "Germany"), ("Country", "Poland"), ("Country", "New Zealand"), ("Country", "United Arab Emirates"), ("Country", "Nigeria"), ("Country", "Australia"), ("Country", "South Africa")],
  "facts": ["Since 1994", "1,000+ investors", "NRIs in 10 countries", "Fully online", "ARN 24454"],
  "wa": "Hi, I'm an NRI and I'd like help investing in Indian mutual funds.",
  "body": """  <h2>The short version</h2>
  <p>NRIs can invest in Indian mutual funds. You need NRI KYC, an NRE or NRO bank account to invest from, and a fund house that accepts residents of your country. Gains are taxed in India at source when you redeem, and you may get credit for that tax in your country of residence under its tax treaty with India.</p>

  <h2>Step by step</h2>
  <ol class="steps">
    <li><strong>NRI KYC.</strong> PAN, passport, overseas address proof, a photo, and your FATCA/CRS declaration. If you did KYC as a resident, it needs updating to NRI status.</li>
    <li><strong>Bank account.</strong> Invest from an NRE or NRO account. Your old resident savings account must be converted to NRO once you become an NRI.</li>
    <li><strong>Pick fund houses that accept you.</strong> This matters most for the US and Canada; see below.</li>
    <li><strong>Invest by SIP or lumpsum.</strong> Same funds, same process as a resident once the paperwork is done.</li>
    <li><strong>Redeem and repatriate.</strong> Proceeds go back to the account you invested from. Tax is deducted at source first.</li>
  </ol>

  <h2>NRE or NRO?</h2>
  <table class="tbl">
    <tr><th></th><th>NRE account</th><th>NRO account</th></tr>
    <tr><td>Money that goes in</td><td>Money earned abroad</td><td>Money earned in India (rent, pension, dividends) and money from abroad</td></tr>
    <tr><td>Taking it back out</td><td>Fully repatriable</td><td>Repatriable up to USD 1 million per financial year, with paperwork</td></tr>
    <tr><td>Best for</td><td>Investing your overseas savings</td><td>Investing income you already earn in India</td></tr>
  </table>

  <h2>If you live in the US or Canada</h2>
  <p>Because of FATCA and related reporting rules, only some Indian fund houses accept investments from US and Canada residents, and some ask for extra declarations or physical paperwork. It is still very possible; you just have a smaller menu. We'll tell you which fund houses currently accept your situation before you fill a single form. Details in our <a href="/blog/nri-mutual-fund-fatca-rules.html">FATCA guide</a>.</p>

  <h2>Tax, in one paragraph</h2>
  <p>When you redeem, the fund house deducts tax at source (TDS) on your gains. The rate depends on the type of fund and how long you held it. Your country of residence may also tax the gain, and a tax treaty (DTAA) usually lets you claim credit for the Indian tax. US residents in particular should speak to a tax professional about how Indian funds are treated there. Read our <a href="/blog/nri-mutual-fund-taxation-and-tds.html">NRI tax and TDS guide</a>.</p>

  <h2>Rules by country</h2>
  <p>The India side is the same everywhere. What changes is whether fund houses accept you and how your home country taxes the gains:</p>
  <ul>
    <li><a href="/nri-mutual-funds-usa.html">NRIs in the USA</a>: FATCA, a smaller list of fund houses, PFIC rules</li>
    <li><a href="/nri-mutual-funds-uk.html">NRIs in the UK</a>: most fund houses accept you; reporting-fund rules</li>
    <li><a href="/nri-mutual-funds-canada.html">NRIs in Canada</a>: a smaller list of fund houses, foreign property reporting</li>
    <li><a href="/nri-mutual-funds-germany.html">NRIs in Germany</a>: German investment fund tax and the advance lump sum</li>
    <li><a href="/nri-mutual-funds-poland.html">NRIs in Poland</a>: the 19% capital gains tax and treaty credit</li>
    <li><a href="/nri-mutual-funds-new-zealand.html">NRIs in New Zealand</a>: the foreign investment fund (FIF) rules</li>
    <li><a href="/nri-mutual-funds-uae.html">NRIs in the UAE</a>: no UAE income tax, so Indian TDS matters most</li>
    <li><a href="/nri-mutual-funds-nigeria.html">NRIs in Nigeria</a>: KYC, NRE/NRO and repatriation</li>
    <li><a href="/nri-mutual-funds-australia.html">NRIs in Australia</a>: capital gains tax and the 12-month discount</li>
    <li><a href="/nri-mutual-funds-south-africa.html">NRIs in South Africa</a>: capital gains inclusion and exchange control</li>
  </ul>

  <h2>Why NRIs use us</h2>
  <ul>
    <li><strong>Someone in India who picks up.</strong> Time zones are hard. We work on WhatsApp and schedule calls for your evening.</li>
    <li><strong>Your parents are next door.</strong> Our office is in Bharuch; many NRI clients' families visit us in person.</li>
    <li><strong>The whole family in one place.</strong> Your parents' retirement income, your own investments, and your children's goals, planned together.</li>
  </ul>""",
  "faq": [
   ("Can NRIs invest in Indian mutual funds?", "Yes. NRIs can invest through an NRE or NRO account after completing NRI KYC. Residents of the US and Canada can invest too, but only with fund houses that accept them."),
   ("Can I invest from the US?", "Yes, with the fund houses that accept US residents. Some ask for additional declarations. We'll tell you which ones currently accept your situation."),
   ("Is the money repatriable?", "Investments made from an NRE account are fully repatriable. Investments from an NRO account are repatriable up to USD 1 million per financial year, with the required paperwork."),
   ("Is tax deducted when I redeem?", "Yes. The fund house deducts TDS on your capital gains at redemption. You may be able to claim credit for it in your country of residence."),
   ("Do I need to come to India?", "Usually not. KYC and investing can be done online; a few fund houses ask for physical documents. Family members in Bharuch can also meet us at our office."),
  ],
  "next": '<a href="/blog/nri-mutual-fund-investment-guide.html">Full NRI investment guide</a> · <a href="/blog/kyc-for-nri-investors.html">NRI KYC</a> · <a href="/blog/nri-repatriation-of-mutual-fund-proceeds.html">Repatriation</a> · <a href="/blog/nri-to-resident-what-happens-to-your-funds.html">Moving back to India</a>',
 },
 {
  "slug": "nj-wealth-partner-bharuch",
  "crumb": "NJ Wealth Partner in Bharuch",
  "title": "NJ Wealth Partner Office in Bharuch | Real Value, College Road (ARN 24454)",
  "og": "NJ Wealth Partner Office in Bharuch | Real Value",
  "desc": "Looking for an NJ Wealth office in Bharuch? Real Value is an NJ India business partner on College Road, Bharuch (AMFI ARN 24454). Open NJ E-Wealth accounts, start SIPs, review your NJ portfolio. Free review on WhatsApp.",
  "h1": "NJ Wealth Partner Office in Bharuch",
  "lede": "Real Value is an NJ India business partner with an office on College Road, Bharuch. If you're looking for an NJ Wealth office near you to open an account, start a SIP or get help with an existing NJ portfolio, this is it.",
  "areas": [("City", "Bharuch"), ("City", "Ankleshwar"), ("City", "Dahej")],
  "facts": ["NJ India Business Partner", "ARN 24454", "Since 1994", "★ 5.0 on Google"],
  "wa": "Hi, I'm looking for an NJ Wealth office in Bharuch.",
  "body": """  <h2>What NJ Wealth is</h2>
  <p>NJ Wealth is a large financial products distribution network in India. Its business partners, like Real Value, work directly with investors, while NJ provides the platform behind them: transactions, consolidated reports and an online account where you can see all your investments.</p>

  <h2>What you can do with us</h2>
  <ul>
    <li><strong>Open an NJ E-Wealth account</strong> and complete KYC, in person or online.</li>
    <li><strong>Start SIPs and lumpsum investments</strong> across mutual funds, with a plan tied to your goals.</li>
    <li><strong>Get help with an existing NJ portfolio</strong>: statements, transaction issues, nominee updates, redemptions.</li>
    <li><strong>A free review</strong> of everything you hold, whether it's with NJ or not.</li>
    <li><strong>Log in to your account</strong> any time through the <a href="https://ewa.njindiaonline.com/ewa/login" target="_blank" rel="noopener">E-Wealth login</a>.</li>
  </ul>

""" + PROCESS,
  "faq": [
   ("Is there an NJ Wealth office in Bharuch?", "Yes. Real Value is an NJ India business partner at 702, 7X The Business Hub, College Road, Bharuch. Open Monday to Saturday, 10am to 6pm."),
   ("Can you help with my existing NJ account?", "Yes. We help with statements, transactions, KYC and nominee updates, and redemptions, and we can review the portfolio."),
   ("Do I have to pay to open an account?", "No. Opening an account and the portfolio review are free. As a distributor we earn commission from fund houses on regular plans."),
   ("How do I log in to my NJ account?", "Use the NJ E-Wealth login. If you've lost access, WhatsApp us and we'll help you reset it."),
  ],
  "next": '<a href="/mutual-fund-distributor-bharuch.html">Mutual fund distributor in Bharuch</a> · <a href="/blog/consolidated-account-statement-cas.html">Your consolidated account statement</a> · <a href="/blog.html">All guides</a>',
 },
]


# ---- NRI country pages: the India side is shared; the home-country section is
# deliberately short and only states rules we are sure of, with a pointer to a
# local tax adviser. Countries = where Real Value actually has NRI investors.
def country_page(c):
    body = f"""  <h2>Can NRIs in {c['in']} invest in Indian mutual funds?</h2>
  <p>{c['can']}</p>

  <h2>The India side, step by step</h2>
  <ol class="steps">
    <li><strong>NRI KYC.</strong> PAN, passport, {c['addr']} address proof, a photo and a FATCA/CRS declaration. Verification is usually by video, so you don't need to fly home.</li>
    <li><strong>An NRE or NRO account.</strong> NRE for money earned abroad (fully repatriable); NRO for income earned in India.</li>
    <li><strong>The right fund houses.</strong> {c['amc']}</li>
    <li><strong>SIP or lumpsum.</strong> Same funds and process as a resident once the paperwork is done.</li>
    <li><strong>Tax at source in India.</strong> When you redeem, TDS is deducted on your gains first. Details in our <a href="/blog/nri-mutual-fund-taxation-and-tds.html">NRI tax and TDS guide</a>.</li>
  </ol>

  <h2>Tax in {c['name']}: what to know</h2>
  <ul>
{''.join(f'    <li>{x}</li>' + chr(10) for x in c['tax'])}  </ul>
  <p>We handle the India side. For your {c['name']} tax return, speak to a tax adviser in {c['name']} who knows foreign funds, and bring them your capital gains statement, which we help you get.</p>

  <h2>Why NRIs in {c['name']} use us</h2>
  <ul>
    <li><strong>We already work with NRI investors in {c['name']}.</strong> The paperwork for your country isn't new to us.</li>
    <li><strong>Time zones handled.</strong> WhatsApp, and calls scheduled for your evening.</li>
    <li><strong>Your parents can visit us.</strong> Our office is on College Road in Bharuch; family members in India are welcome.</li>
  </ul>"""
    return {
        "slug": f"nri-mutual-funds-{c['slug']}",
        "crumb": f"Indian Mutual Funds for NRIs in {c['name']}",
        "place": "India",
        "title": f"Indian Mutual Funds for NRIs in {c['name']}: {c['hook']} | Real Value",
        "og": f"Indian Mutual Funds for NRIs in {c['name']} | Real Value",
        "desc": c["desc"],
        "h1": f"Indian Mutual Funds for NRIs in {c['name']}",
        "lede": f"Real Value works with NRI investors in {c['name']} from our office in Bharuch, Gujarat, running since 1994. {c['lede']}",
        "areas": [("Country", c["country"]), ("Country", "India")],
        "facts": ["Since 1994", "1,000+ investors", f"NRI investors in {c['name']}", "Fully online", "ARN 24454"],
        "wa": f"Hi, I'm an NRI in {c['name']} and I'd like help investing in Indian mutual funds.",
        "body": body,
        "faq": c["faq"] + [("Is the review free?", "Yes. No fee and no obligation.")],
        "next": '<a href="/nri-mutual-fund-investment-india.html">NRI investing overview</a> · <a href="/blog/kyc-for-nri-investors.html">NRI KYC</a> · <a href="/blog/nri-repatriation-of-mutual-fund-proceeds.html">Repatriation</a>',
    }


COUNTRIES = [
 dict(slug="usa", name="the USA", country="United States", **{"in": "the USA"}, addr="US",
  hook="FATCA, PFIC and Which Fund Houses Accept You",
  desc="Yes, NRIs in the USA can invest in Indian mutual funds, but only with fund houses that accept US residents. FATCA, PFIC, TDS and repatriation explained. Real Value, ARN 24454, since 1994.",
  lede="US residents can invest in India; the hard part is choosing fund houses that accept you and understanding how the US taxes Indian funds.",
  can="Yes. Because of FATCA reporting, only some Indian fund houses accept investments from US residents, and some ask for extra declarations at the time of investing. The menu is smaller, not empty. We check which fund houses currently accept your situation before you fill a single form.",
  amc="For US residents this is the step that matters most. We confirm current acceptance before you apply; it changes from time to time.",
  tax=["The US taxes its residents on worldwide income, so gains on Indian funds are reportable in the US too.",
       "Indian mutual funds are generally treated as <strong>PFICs</strong> (passive foreign investment companies) under US tax law. PFIC rules can mean a higher US tax bill and a Form 8621 filing. This is the single most important thing to discuss with a US tax professional before you invest.",
       "If your foreign accounts together cross USD 10,000 at any point in the year, you file an FBAR.",
       "The India–US tax treaty generally lets you claim credit for tax already deducted in India."],
  faq=[("Can a US citizen or green card holder invest in Indian mutual funds?", "Yes, with fund houses that accept US residents. Some ask for additional declarations. We tell you which ones currently accept your situation."),
       ("Are Indian mutual funds PFICs for US tax?", "Generally, yes. PFIC rules can increase your US tax and require Form 8621. Speak to a US tax professional before investing.")]),
 dict(slug="uk", name="the UK", country="United Kingdom", **{"in": "the UK"}, addr="UK",
  hook="KYC, TDS and UK Tax",
  desc="NRIs in the UK can invest in most Indian mutual funds. NRI KYC, NRE vs NRO, TDS, repatriation, and why UK reporting-fund rules matter. Real Value, ARN 24454, since 1994.",
  lede="UK residents don't face the restrictions that US and Canada residents do, so most fund houses are open to you.",
  can="Yes. UK residents don't face the FATCA-related restrictions that US and Canada residents do, so most Indian fund houses accept you once your NRI KYC is complete.",
  amc="UK residents can invest with most fund houses; we still confirm before you apply.",
  tax=["The UK generally taxes its residents on worldwide income and gains.",
       "Most Indian mutual funds are not on HMRC's list of <strong>reporting funds</strong>. Gains on non-reporting offshore funds are generally taxed as income, not as capital gains, which usually means a higher rate.",
       "The India–UK tax treaty generally lets you claim credit for tax deducted in India."],
  faq=[("Can NRIs in the UK invest in Indian mutual funds?", "Yes. UK residents can invest with most Indian fund houses after completing NRI KYC, from an NRE or NRO account."),
       ("How are Indian mutual fund gains taxed in the UK?", "Most Indian funds are non-reporting funds for HMRC, so gains are generally taxed as income rather than capital gains. Confirm with a UK tax adviser.")]),
 dict(slug="canada", name="Canada", country="Canada", **{"in": "Canada"}, addr="Canadian",
  hook="Which Fund Houses Accept You, T1135 and Tax",
  desc="NRIs in Canada can invest in Indian mutual funds with fund houses that accept Canadian residents. KYC, TDS, T1135 reporting and repatriation. Real Value, ARN 24454, since 1994.",
  lede="Canadian residents can invest in India, but the list of fund houses that accept you is shorter than for most countries.",
  can="Yes. Like US residents, Canada residents can invest only with fund houses that accept them, and some ask for additional documents. We check current acceptance before you apply.",
  amc="For Canada residents this is the step that matters most. We confirm current acceptance before you apply.",
  tax=["Canada taxes its residents on worldwide income, so gains on Indian funds are reportable in Canada.",
       "If the total cost of your foreign property (including Indian mutual funds) is more than CAD 100,000 at any time in the year, you file Form <strong>T1135</strong>.",
       "The India–Canada tax treaty generally lets you claim a foreign tax credit for tax deducted in India."],
  faq=[("Can NRIs in Canada invest in Indian mutual funds?", "Yes, with fund houses that accept Canadian residents. The list is smaller than for most countries; we tell you which ones currently accept you."),
       ("Do I need to report Indian mutual funds in Canada?", "If the cost of your foreign property is over CAD 100,000 at any time in the year, you file Form T1135. Confirm details with a Canadian tax adviser.")]),
 dict(slug="germany", name="Germany", country="Germany", **{"in": "Germany"}, addr="German",
  hook="KYC, TDS and German Fund Tax",
  desc="NRIs in Germany can invest in most Indian mutual funds. NRI KYC, NRE vs NRO, TDS, and how German investment fund tax (Vorabpauschale) applies. Real Value, ARN 24454, since 1994.",
  lede="Germany isn't one of the restricted countries, so most fund houses are open to you; the extra work is on the German tax side.",
  can="Yes. Residents of Germany don't face the restrictions US and Canada residents do, so most Indian fund houses accept you once your NRI KYC is complete.",
  amc="Residents of Germany can invest with most fund houses; we still confirm before you apply.",
  tax=["Germany taxes its residents on worldwide investment income, including gains on Indian funds.",
       "Indian mutual funds fall under Germany's Investment Tax Act (<strong>InvStG</strong>) as foreign investment funds. That includes the annual advance lump sum (<strong>Vorabpauschale</strong>) on accumulating funds, and a partial exemption (<strong>Teilfreistellung</strong>) for funds that qualify as equity funds.",
       "Foreign funds are usually declared in Anlage KAP-INV of your German return.",
       "The India–Germany tax treaty generally lets you claim credit for tax deducted in India."],
  faq=[("Can Indians living in Germany invest in Indian mutual funds?", "Yes. As an NRI you can invest with most Indian fund houses after NRI KYC, from an NRE or NRO account."),
       ("How does Germany tax Indian mutual funds?", "As foreign investment funds under the InvStG, including the Vorabpauschale and partial exemptions for equity funds. Confirm with a German tax adviser (Steuerberater).")]),
 dict(slug="poland", name="Poland", country="Poland", **{"in": "Poland"}, addr="Polish",
  hook="KYC, TDS and Polish Tax",
  desc="NRIs in Poland can invest in most Indian mutual funds. NRI KYC, NRE vs NRO, TDS, repatriation, and Poland's 19% tax on capital gains. Real Value, ARN 24454, since 1994.",
  lede="Poland isn't one of the restricted countries, so most fund houses are open to you.",
  can="Yes. Residents of Poland don't face the restrictions US and Canada residents do, so most Indian fund houses accept you once your NRI KYC is complete.",
  amc="Residents of Poland can invest with most fund houses; we still confirm before you apply.",
  tax=["Poland taxes its residents on worldwide income.",
       "Capital gains, including gains on foreign funds, are generally taxed at a flat <strong>19%</strong> and declared on <strong>PIT-38</strong>.",
       "The India–Poland tax treaty generally lets you credit tax deducted in India against Polish tax."],
  faq=[("Can Indians living in Poland invest in Indian mutual funds?", "Yes. As an NRI you can invest with most Indian fund houses after NRI KYC, from an NRE or NRO account."),
       ("How are Indian mutual fund gains taxed in Poland?", "Generally at the flat 19% capital gains rate, declared on PIT-38, with credit for Indian tax under the treaty. Confirm with a Polish tax adviser.")]),

 dict(slug="new-zealand", name="New Zealand", country="New Zealand", **{"in": "New Zealand"}, addr="New Zealand",
  hook="KYC, TDS and the FIF Rules",
  desc="NRIs in New Zealand can invest in most Indian mutual funds. NRI KYC, NRE vs NRO, TDS, and how New Zealand's foreign investment fund (FIF) rules apply. Real Value, ARN 24454, since 1994.",
  lede="New Zealand isn't one of the restricted countries, so most fund houses are open to you; the thing to plan for is New Zealand's FIF regime.",
  can="Yes. Residents of New Zealand don't face the restrictions US and Canada residents do, so most Indian fund houses accept you once your NRI KYC is complete.",
  amc="Residents of New Zealand can invest with most fund houses; we still confirm before you apply.",
  tax=["New Zealand taxes its residents on worldwide income.",
       "Indian mutual funds are generally <strong>foreign investment funds (FIF)</strong>. If the total cost of your FIF interests is over NZD 50,000, you're usually taxed each year on a deemed return, commonly the fair dividend rate method (5% of the opening market value), whether or not you sell.",
       "Below that threshold, individuals are generally outside the FIF rules and taxed on distributions instead.",
       "New migrants may qualify as transitional residents, which exempts most foreign income for about four years.",
       "The India–New Zealand tax treaty generally lets you claim credit for tax deducted in India."],
  faq=[("Can Indians living in New Zealand invest in Indian mutual funds?", "Yes. As an NRI you can invest with most Indian fund houses after NRI KYC, from an NRE or NRO account."),
       ("Do the FIF rules apply to Indian mutual funds?", "Generally yes, once the total cost of your foreign fund holdings is over NZD 50,000. Confirm with a New Zealand tax adviser.")]),
 dict(slug="uae", name="the UAE", country="United Arab Emirates", **{"in": "the UAE"}, addr="UAE",
  hook="Abu Dhabi &amp; Dubai: KYC, TDS and Tax",
  desc="NRIs in the UAE (Abu Dhabi, Dubai) can invest in most Indian mutual funds. NRI KYC, NRE vs NRO, TDS, repatriation, and why Indian tax is your main cost. Real Value, ARN 24454, since 1994.",
  lede="Most fund houses accept UAE residents, and the UAE has no personal income tax, so the tax that matters is the one deducted in India.",
  can="Yes. Residents of the UAE, whether in Abu Dhabi, Dubai or another emirate, can invest with most Indian fund houses once their NRI KYC is complete.",
  amc="UAE residents can invest with most fund houses; we still confirm before you apply.",
  tax=["The UAE doesn't levy personal income tax on individuals, so there's no UAE tax on your Indian fund gains.",
       "That makes the <strong>TDS deducted in India</strong> your main tax cost, and there's no home-country tax to set it against. Fund choice and holding period matter more for you than for most NRIs.",
       "Whether the India–UAE tax treaty reduces Indian tax on mutual fund gains is a contested question. Get a chartered accountant's view before relying on it."],
  faq=[("Can NRIs in Dubai or Abu Dhabi invest in Indian mutual funds?", "Yes. UAE residents can invest with most Indian fund houses after NRI KYC, from an NRE or NRO account."),
       ("Do I pay tax in the UAE on Indian mutual fund gains?", "The UAE has no personal income tax, so generally no. Tax is deducted in India when you redeem.")]),
 dict(slug="nigeria", name="Nigeria", country="Nigeria", **{"in": "Nigeria"}, addr="Nigerian",
  hook="KYC, NRE/NRO and Repatriation",
  desc="NRIs in Nigeria (Lagos, Abuja) can invest in most Indian mutual funds. NRI KYC, NRE vs NRO, TDS and repatriation explained. Real Value, ARN 24454, since 1994.",
  lede="Many Indian families in Lagos and Abuja keep savings in India. Most fund houses accept residents of Nigeria.",
  can="Yes. Residents of Nigeria don't face the restrictions US and Canada residents do, so most Indian fund houses accept you once your NRI KYC is complete.",
  amc="Residents of Nigeria can invest with most fund houses; we still confirm before you apply.",
  tax=["For NRIs in Nigeria, an <strong>NRE account</strong> matters: money you send from abroad, and the gains on it, can be taken back out of India without limits.",
       "Nigeria's tax laws were overhauled with reforms taking effect in 2026. Ask a Nigerian tax adviser how foreign investment gains are treated for you."],
  faq=[("Can Indians living in Nigeria invest in Indian mutual funds?", "Yes. As an NRI you can invest with most Indian fund houses after NRI KYC, from an NRE or NRO account."),
       ("Can I take the money back to Nigeria?", "Money invested from an NRE account is fully repatriable. From an NRO account, repatriation is allowed up to USD 1 million a financial year after the required forms. See our repatriation guide.")]),
 dict(slug="australia", name="Australia", country="Australia", **{"in": "Australia"}, addr="Australian",
  hook="KYC, TDS and Australian Tax",
  desc="NRIs in Australia can invest in most Indian mutual funds. NRI KYC, NRE vs NRO, TDS, repatriation, and how Australian capital gains tax applies. Real Value, ARN 24454, since 1994.",
  lede="Australia isn't one of the restricted countries, so most fund houses are open to you.",
  can="Yes. Residents of Australia don't face the restrictions US and Canada residents do, so most Indian fund houses accept you once your NRI KYC is complete.",
  amc="Residents of Australia can invest with most fund houses; we still confirm before you apply.",
  tax=["Australia taxes its residents on worldwide income, including gains on Indian funds.",
       "Gains are subject to <strong>capital gains tax</strong>. Individuals who hold for more than 12 months generally get a 50% discount on the gain.",
       "Temporary residents (on a temporary visa) are generally not taxed in Australia on most foreign income and gains.",
       "The India–Australia tax treaty generally lets you claim a foreign income tax offset for tax deducted in India."],
  faq=[("Can Indians living in Australia invest in Indian mutual funds?", "Yes. As an NRI you can invest with most Indian fund houses after NRI KYC, from an NRE or NRO account."),
       ("How are Indian mutual fund gains taxed in Australia?", "Generally as capital gains, with a 50% discount for individuals holding over 12 months, and an offset for tax paid in India. Confirm with an Australian tax adviser.")]),
 dict(slug="south-africa", name="South Africa", country="South Africa", **{"in": "South Africa"}, addr="South African",
  hook="KYC, TDS and SA Tax",
  desc="NRIs in South Africa can invest in most Indian mutual funds. NRI KYC, NRE vs NRO, TDS, exchange control, and how South African capital gains tax applies. Real Value, ARN 24454, since 1994.",
  lede="South Africa isn't one of the restricted countries, so most fund houses are open to you; the extra step is exchange control on the South African side.",
  can="Yes. Residents of South Africa don't face the restrictions US and Canada residents do, so most Indian fund houses accept you once your NRI KYC is complete.",
  amc="Residents of South Africa can invest with most fund houses; we still confirm before you apply.",
  tax=["South Africa taxes its residents on worldwide income.",
       "For individuals, <strong>40% of a net capital gain</strong> is included in taxable income, after the annual exclusion.",
       "Sending money out of South Africa falls under exchange control: individuals have annual allowances, and the larger foreign investment allowance needs SARS approval.",
       "The India–South Africa tax treaty generally lets you claim credit for tax deducted in India."],
  faq=[("Can Indians living in South Africa invest in Indian mutual funds?", "Yes. As an NRI you can invest with most Indian fund houses after NRI KYC, from an NRE or NRO account."),
       ("How are Indian mutual fund gains taxed in South Africa?", "As capital gains: individuals include 40% of the net gain in taxable income, with credit for tax paid in India. Confirm with a South African tax adviser.")]),
]
PAGES += [country_page(c) for c in COUNTRIES]


# ---- Gujarat comparison page. Rules: only AMFI data, only firms (no individuals),
# sorted by AUM (never "best"), Real Value kept OUT of the ranked rows because its
# AUM is under NJ's ARN (owner confirmed 2026-12-24), so it has no AMFI entry. City + ARN checked on AMFI's locator.
# AUM = FY 2024-25 average, Rs crore, from ACDVol-2024-2025.pdf. Update both yearly.
AMFI_PDF = "https://portal.amfiindia.com/spages/ACDVol-2024-2025.pdf"
AMFI_LOCATE = "https://www.amfiindia.com/locate-distributor"
GUJARAT_FIRMS = [  # (name, city, ARN, average AUM in Rs crore)
    ("NJ IndiaInvest Pvt Ltd", "Surat", "0155", 227080),
    ("Prudent Corporate Advisory Services Ltd", "Ahmedabad", "9992", 99591),
    ("Wealth First Portfolio Managers Ltd", "Ahmedabad", "13595", 4694),
    ("Jhaveri Securities Ltd", "Vadodara", "3524", 2212),
    ("Surat Commercial Pvt Ltd", "Surat", "95221", 377),
    ("Marwadi Shares and Finance Ltd", "Rajkot", "42506", 302),
    ("Credence Finvest", "Ahmedabad", "244907", 276),
    ("Jainam Broking Ltd", "Surat", "39208", 251),
    ("Madhuvan Securities Pvt Ltd", "Ahmedabad", "7858", 1726),
    ("Shalibhadra Mutual Fund Distributors LLP", "Ahmedabad", "109950", 995),
    ("Ashutosh Financial Services Pvt Ltd", "Rajkot", "189", 796),
    ("Ckredence Investment Services Pvt Ltd", "Surat", "52902", 381),
    ("Wealthstreet Financial Services Pvt Ltd", "Ahmedabad", "118251", 200),
    ("Concept Investwell Pvt Ltd", "Surat", "143015", 154),
    ("Dhanesvari Commodities Pvt Ltd", "Vadodara", "54850", 151),
]


def inr(n):
    """Indian digit grouping: 227080 -> 2,27,080."""
    s = str(n)
    head, tail = s[:-3], s[-3:]
    parts = []
    while head:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ",".join(parts + [tail])


def compare_page():
    firms = sorted(GUJARAT_FIRMS, key=lambda f: -f[3])
    n = len(firms)
    rows = "\n".join(f"    <tr><td>{a}</td><td>{c}</td><td>{arn}</td><td style='white-space:nowrap'>{inr(aum)}</td></tr>" for a, c, arn, aum in firms)
    top, second = firms[0], firms[1]
    body = f"""  <div class="card"><p style="margin:0"><strong>Who wrote this:</strong> Real Value, a mutual fund distributor in Bharuch (ARN 24454). We compete with some of these firms, and we are a business partner of NJ India, the largest one. So we used AMFI's numbers instead of our opinion, and we left ourselves out of the sorted table.</p></div>

  <h2>{n} Gujarat firms, sorted by AUM</h2>
  <table class="tbl">
    <tr><th>Firm</th><th>City</th><th>ARN</th><th>AUM, ₹ crore</th></tr>
{rows}
  </table>
  <p>AUM is the average for the year, from <a href="{AMFI_PDF}" target="_blank" rel="noopener">AMFI's distributor disclosure for FY 2024-25</a>, rounded to the nearest crore. City and ARN are from <a href="{AMFI_LOCATE}" target="_blank" rel="noopener">AMFI's distributor locator</a>, checked on 24 December 2026.</p>

  <h3>How to read the table</h3>
  <ul>
    <li><strong>The order is size, not quality.</strong> AMFI doesn't rank distributors, and neither do we.</li>
    <li><strong>AUM is firm-wide.</strong> It counts investors everywhere, not only in Gujarat.</li>
    <li><strong>The list isn't complete.</strong> AMFI's disclosure doesn't show cities, so we checked firms one by one. Banks and individual distributors are left out. If your Gujarat firm belongs here, <a href="mailto:info@realvalueportfolio.com">write to us</a> and we'll check it and add it.</li>
    <li><strong>Small practices are mostly missing.</strong> AMFI's disclosure covers distributors above set size limits.</li>
  </ul>

  <h2>Where Real Value fits</h2>
  <p>We are an NJ India business partner, and our clients' investments are held under NJ's ARN. That's why Real Value has no entry of its own in AMFI's disclosure: our AUM is part of NJ's figure at the top of the table. These are our own details:</p>
  <table class="tbl">
    <tr><th>Firm</th><th>City</th><th>ARN</th><th>Our own published figures</th></tr>
    <tr><td><a href="/mutual-fund-distributor-bharuch.html">Real Value</a></td><td>Bharuch</td><td>24454</td><td>Since 1994, 1,000+ investors, ₹100 Cr+ AUM held under NJ's ARN, 5.0 on Google from 63 reviews</td></tr>
  </table>
  <p>We are a small family practice next to the names above. You deal with the same people each time. If you want a branch in every city or a large broking platform, one of the bigger firms may suit you better.</p>

  <h2>Large firm or small practice?</h2>
  <table class="tbl">
    <tr><th>What matters to you</th><th>What to ask</th></tr>
    <tr><td>One person who knows your family's money</td><td>Who will handle my account, and how often does that person change?</td></tr>
    <tr><td>Stocks, demat and funds in one place</td><td>Do you offer broking too, and what does it cost?</td></tr>
    <tr><td>Help when markets fall</td><td>What did you tell clients in March 2020?</td></tr>
    <tr><td>Knowing what you pay</td><td>What commission do you earn on each fund you suggest?</td></tr>
    <tr><td>Service after the sale</td><td>Who handles nominee changes, redemptions and tax statements?</td></tr>
  </table>
  <p>Every distributor here earns commission from fund houses on regular plans, and so do we. If you want fee-only advice and direct plans, you need a SEBI-registered investment adviser. Read <a href="/blog/mutual-fund-distributor-vs-investment-adviser.html">distributor vs adviser</a>.</p>

  <h2>Check any distributor in two minutes</h2>
  <ol class="steps">
    <li><strong>Look up the ARN</strong> on <a href="{AMFI_LOCATE}" target="_blank" rel="noopener">AMFI's locator</a>. The name, city and validity date should match what you were told.</li>
    <li><strong>Ask how they are paid.</strong> A straight answer is a good sign.</li>
    <li><strong>Never pay a distributor directly.</strong> Your money should go to the mutual fund, not to a person's bank account.</li>
  </ol>"""
    return {
        "slug": "mutual-fund-distributors-gujarat-compared",
        "crumb": "Mutual Fund Distributors in Gujarat Compared",
        "place": "Gujarat, India",
        "title": f"Mutual Fund Distributors in Gujarat: {n} Firms Compared by AUM (AMFI Data)",
        "og": f"Mutual Fund Distributors in Gujarat: {n} Firms Compared",
        "desc": f"{n} mutual fund distributors based in Gujarat, compared by city, ARN and AUM using AMFI's own data. Sorted by size, not opinion, with questions to ask before you choose one.",
        "h1": "Mutual Fund Distributors in Gujarat, Compared",
        "lede": f"The largest mutual fund distributor based in Gujarat is {top[0]} in {top[1]}, with average AUM of ₹{inr(top[3])} crore in FY 2024-25. {second[0]} in {second[1]} is next, with ₹{inr(second[3])} crore. Size alone won't tell you who suits you, so this page also covers what to ask.",
        "areas": [("State", "Gujarat")],
        "facts": ["Source: AMFI, FY 2024-25", "Sorted by AUM", "Checked 24 December 2026", "Written by Real Value, ARN 24454"],
        "wa": "Hi, I read your comparison of Gujarat mutual fund distributors and I'd like a free portfolio review.",
        "body": body,
        "faq": [
            ("Which is the largest mutual fund distributor in Gujarat?", f"By AMFI's FY 2024-25 disclosure, {top[0]}, based in {top[1]}, with average AUM of ₹{inr(top[3])} crore. {second[0]}, based in {second[1]}, is next with ₹{inr(second[3])} crore."),
            ("Who is the best mutual fund distributor in Gujarat?", "There is no official answer. AMFI does not rank distributors. Compare registration, how they are paid, who will handle your account and what service you get after investing."),
            ("Does a higher AUM mean a better distributor?", "No. AUM shows size. It says nothing about the service you will get or whether the funds suggested suit your goals."),
            ("Why isn't Real Value in the sorted table?", "Real Value is an NJ India business partner and its clients' investments are held under NJ's ARN, so AMFI counts them in NJ's figure. We show our own published figures separately and label them as ours."),
            ("How do I check if a distributor is genuine?", "Search the name or ARN on AMFI's Locate a Mutual Fund Distributor page and check that the name, city and validity date match."),
        ],
        "next": '<a href="/mutual-fund-distributor-gujarat.html">Investing with Real Value in Gujarat</a> · <a href="/blog/mutual-fund-distributor-vs-investment-adviser.html">Distributor vs adviser</a> · <a href="/blog/direct-vs-regular-mutual-fund-plan.html">Direct vs regular plans</a>',
    }


PAGES.append(compare_page())


def main():
    links = {p.name for p in (ROOT / "blog").glob("*.html")}
    for p in PAGES:
        html = page(p)
        for href in __import__("re").findall(r'href="/blog/([^"]+)"', html):
            assert href in links, f"{p['slug']}: missing blog link {href}"
        (ROOT / f"{p['slug']}.html").write_text(html, encoding="utf-8")
        print("wrote", p["slug"])
    sm = (ROOT / "sitemap.xml").read_text()
    for p in PAGES:
        loc = f"{SITE}/{p['slug']}.html"
        if loc not in sm:
            sm = sm.replace("</urlset>", f"  <url>\n    <loc>{loc}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.9</priority>\n  </url>\n</urlset>", 1)
    (ROOT / "sitemap.xml").write_text(sm)
    __import__("sitemap_dates").stamp()


if __name__ == "__main__":
    main()
