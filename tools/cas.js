/* Real Value CAS analyser. Everything runs in the browser: the PDF is read with pdf.js,
   parsed here, and never sent anywhere. Supports the CAMS + KFintech *detailed* CAS. */
(function (root) {
  "use strict";
  const MON = { jan: 0, feb: 1, mar: 2, apr: 3, may: 4, jun: 5, jul: 6, aug: 7, sep: 8, oct: 9, nov: 10, dec: 11 };
  const DATE = /^(\d{2})-([A-Za-z]{3})-(\d{4})\b/;
  const NUM = /\(?-?[\d,]+\.\d+\)?/g;
  const ISIN = /\bINF[A-Z0-9]{9}\b/;

  function toDate(s) { const m = DATE.exec(s); return m ? new Date(Date.UTC(+m[3], MON[m[2].toLowerCase()], +m[1])) : null; }
  function num(s) { const neg = /^\(|^-|\)$/.test(s); const v = parseFloat(s.replace(/[(),-]/g, "")); return neg ? -v : v; }

  function xirr(flows) {
    if (flows.length < 2) return null;
    flows = flows.slice().sort((a, b) => a[0] - b[0]);
    const t0 = flows[0][0];
    const f = r => flows.reduce((s, [d, a]) => s + a / Math.pow(1 + r, (d - t0) / 31557600000), 0);
    let lo = -0.99, hi = 10;
    if (f(lo) * f(hi) > 0) return null;
    for (let i = 0; i < 200; i++) { const m = (lo + hi) / 2; if (f(lo) * f(m) <= 0) hi = m; else lo = m; }
    return (lo + hi) / 2;
  }

  /* lines: array of text lines in reading order. Returns {holdings, statementDate, investor, kind} */
  function parse(lines) {
    const text = lines.join("\n");
    if (/NSDL|CDSL|Central Depository|National Securities Depository/i.test(text) && !/CAMS|KFIN|Karvy/i.test(text))
      return { error: "depository" };
    const holdings = []; let cur = null, folio = null, statementDate = null;
    const period = /(\d{2}-[A-Za-z]{3}-\d{4})\s+To\s+(\d{2}-[A-Za-z]{3}-\d{4})/i.exec(text);
    if (period) statementDate = toDate(period[2]);
    const close = () => { if (cur) holdings.push(cur); cur = null; };
    for (let raw of lines) {
      const ln = raw.replace(/\s+/g, " ").trim();
      if (!ln) continue;
      const fm = /Folio No\s*:\s*([0-9A-Za-z\/ ]+?)(?:\s{1,}(?:PAN|KYC|$))/i.exec(ln + " ");
      if (fm) { folio = fm[1].trim(); continue; }
      const im = ISIN.exec(ln);
      if (im && /ISIN/i.test(ln) && !DATE.test(ln)) {
        close();
        let name = ln.slice(0, ln.search(/\(?\s*-?\s*ISIN/i)).replace(/^[A-Z0-9]{1,8}-\s*/, "").replace(/[\s\-–(]+$/, "").trim();
        const adv = /Advisor\s*:\s*([A-Z0-9-]+)/i.exec(ln);
        cur = { name, isin: im[0], folio, advisor: adv ? adv[1] : null, tx: [], units: null, value: null, cost: null, nav: null, valueDate: null };
        continue;
      }
      if (!cur) continue;
      let m;
      if ((m = /Closing Unit Balance\s*:?\s*([\d,]+\.\d+)/i.exec(ln))) cur.units = num(m[1]);
      if ((m = /NAV on (\d{2}-[A-Za-z]{3}-\d{4})\s*:?\s*INR\s*([\d,]+\.\d+)/i.exec(ln))) { cur.nav = num(m[2]); cur.valueDate = toDate(m[1]); }
      if ((m = /(?:Total )?Cost Value\s*:?\s*([\d,]+\.\d+)/i.exec(ln))) cur.cost = num(m[1]);
      if ((m = /Market Value on (\d{2}-[A-Za-z]{3}-\d{4})\s*:?\s*INR\s*([\d,]+\.\d+)/i.exec(ln))) { cur.value = num(m[2]); cur.valueDate = toDate(m[1]); }
      if (/Closing Unit Balance|Market Value on/i.test(ln)) continue;
      const d = toDate(ln);
      if (d) {
        const rest = ln.replace(DATE, "").trim();
        const nums = rest.match(NUM) || [];
        const desc = rest.replace(NUM, "").replace(/\s+/g, " ").trim().toLowerCase();
        if (/opening unit balance/.test(desc)) continue;
        if (nums.length >= 4) {
          const amt = num(nums[0]), units = num(nums[1]);
          cur.tx.push({ d, amt, units, desc });
        } else if (nums.length >= 1) {
          const amt = num(nums[0]);
          if (/stamp duty|stt|tds/.test(desc)) cur.tx.push({ d, amt: Math.abs(amt), units: 0, desc, tax: true });
          else if (/idcw|dividend/.test(desc) && !/reinvest/.test(desc)) cur.tx.push({ d, amt: -Math.abs(amt), units: 0, desc, payout: true });
        }
      }
    }
    close();
    const nameM = /(?:Email Id|Email)\s*:?.*\n?([A-Z][A-Za-z .]+)\n/.exec(text);
    return { holdings, statementDate, kind: holdings.some(h => h.tx.length) ? "detailed" : "summary", investor: null };
  }

  /* data: /tools/data/funds.json  {isin:{ISIN:[slug,cat,plan,name,code,nav]}, perf:{slug:[name,cat,r1,r3,r5]}, cats:{cat:[name,group]}} */
  function analyse(parsed, data) {
    const H = parsed.holdings.filter(h => (h.value || 0) > 1 || (h.units || 0) > 0.001);
    const all = [];
    let total = 0, cost = 0;
    const out = H.map(h => {
      const info = data && data.isin[h.isin];
      const slug = info && info[0], cat = info ? info[1] : null;
      const perf = slug && data.perf[slug];
      const catInfo = cat && data.cats[cat];
      const value = h.value != null ? h.value : (h.units || 0) * (h.nav || (info ? info[5] : 0));
      const vd = h.valueDate || parsed.statementDate || new Date();
      const flows = h.tx.map(t => [t.d, -t.amt]);
      flows.forEach(f => all.push(f));
      const x = value > 0 && flows.length ? xirr(flows.concat([[vd, value]])) : null;
      const c = h.cost != null ? h.cost : h.tx.filter(t => t.amt > 0 && !t.tax).reduce((s, t) => s + t.amt, 0);
      total += value; cost += c;
      const direct = /direct/i.test(h.name) || (info && info[2] === "D") || /^DIRECT$/i.test(h.advisor || "");
      return { name: (info && info[3]) || h.name, rawName: h.name, isin: h.isin, folio: h.folio, slug, cat, catName: catInfo ? catInfo[0] : "Other",
               group: catInfo ? catInfo[1] : "Other", value, cost: c, gain: value - c, xirr: x, direct,
               r3: perf ? perf[3] : null, r5: perf ? perf[4] : null, firstDate: h.tx.length ? h.tx[0].d : null, vd };
    }).filter(h => h.value > 0);
    const vd = out.length ? out.reduce((a, h) => (h.vd > a ? h.vd : a), out[0].vd) : new Date();
    const px = total > 0 && all.length ? xirr(all.concat([[vd, total]])) : null;
    // category medians from perf
    const catVals = {};
    if (data) for (const s in data.perf) { const p = data.perf[s]; (catVals[p[1]] = catVals[p[1]] || []).push(p); }
    const med = (arr) => { arr = arr.filter(v => v != null).sort((a, b) => a - b); return arr.length >= 3 ? arr[Math.floor(arr.length / 2)] : null; };
    out.forEach(h => { if (h.cat && catVals[h.cat]) { h.catR3 = med(catVals[h.cat].map(p => p[3])); h.catR5 = med(catVals[h.cat].map(p => p[4])); } });
    // flags
    const flags = [];
    const byCat = {};
    out.forEach(h => { (byCat[h.catName] = byCat[h.catName] || []).push(h); });
    for (const c in byCat) if (byCat[c].length >= 3 && !/Liquid|Overnight|Index/.test(c))
      flags.push(["overlap", `You hold ${byCat[c].length} ${c.toLowerCase()}s. Funds in the same category often own many of the same stocks, so extra funds add paperwork more than diversification.`]);
    if (out.length > 12) flags.push(["count", `${out.length} funds is a lot to track. Most goals can be covered with 5 to 8.`]);
    const small = out.filter(h => h.value / total < 0.02);
    if (small.length >= 3) flags.push(["small", `${small.length} holdings are each under 2% of your portfolio. They barely move your overall return.`]);
    out.forEach(h => {
      const k = h.r5 != null && h.catR5 != null ? ["5", h.r5, h.catR5] : (h.r3 != null && h.catR3 != null ? ["3", h.r3, h.catR3] : null);
      if (k && k[1] < k[2] - 0.02) flags.push(["lag", `${h.name} returned ${(k[1] * 100).toFixed(1)}% a year over ${k[0]} years, against a category median of ${(k[2] * 100).toFixed(1)}%. Worth a review.`]);
    });
    const groups = {};
    out.forEach(h => { groups[h.group] = (groups[h.group] || 0) + h.value; });
    out.sort((a, b) => b.value - a.value);
    return { holdings: out, total, cost, gain: total - cost, xirr: px, asOf: vd, groups, flags,
             amcs: new Set(out.map(h => h.name.split(" ")[0])).size };
  }

  async function pdfLines(pdfjs, buf, password) {
    const doc = await pdfjs.getDocument({ data: buf, password: password || undefined }).promise;
    const lines = [];
    for (let p = 1; p <= doc.numPages; p++) {
      const page = await doc.getPage(p);
      const tc = await page.getTextContent();
      const rows = [];
      for (const it of tc.items) {
        if (!it.str || !it.str.trim()) continue;
        const y = it.transform[5], x = it.transform[4];
        let r = rows.find(r => Math.abs(r.y - y) < 2.5);
        if (!r) { r = { y, items: [] }; rows.push(r); }
        r.items.push({ x, s: it.str, w: it.width || 0 });
      }
      rows.sort((a, b) => b.y - a.y);
      for (const r of rows) {
        r.items.sort((a, b) => a.x - b.x);
        let s = "", lastEnd = null;
        for (const it of r.items) { s += (lastEnd !== null && it.x - lastEnd > 1 ? " " : "") + it.s; lastEnd = it.x + it.w; }
        lines.push(s);
      }
    }
    return lines;
  }

  root.RVCAS = { parse, analyse, xirr, pdfLines };
  if (typeof module !== "undefined") module.exports = root.RVCAS;
})(typeof window !== "undefined" ? window : globalThis);
