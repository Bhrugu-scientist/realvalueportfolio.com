/* Real Value: shared site script for pages that don't carry the inline homepage
   snippet (blog articles, blog index, city pages).
   1) PostHog analytics + WhatsApp-click conversion event (same project as index.html)
   2) Floating WhatsApp button
   3) On /blog/ articles: a review CTA right after the "Short answer" box */
(function () {
  var WA = "https://api.whatsapp.com/send?phone=919662019850&text=";

  if (!window.posthog || !window.posthog.__loaded) {
    !function(t,e){var o,n,p,r;e.__SV||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}var u=a!==undefined?a:"posthog";o=t.createElement("script"),o.type="text/javascript",o.async=!0,o.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",(n=t.getElementsByTagName("script")[0]).parentNode.insertBefore(o,n);var c=e;a!==undefined&&(c=e[a]=[]),c.people=c.people||[],c.toString=function(t){var e="posthog";return a!==undefined&&(e+="."+a),t||(e+=" (stub)"),e},c.people.toString=function(){return c.toString(1)+" (stub)"},g(c,"capture identify alias people.set people.set_once set_config register register_once unregister opt_out_capturing has_opted_out_capturing opt_in_capturing reset isFeatureEnabled onFeatureFlags getFeatureFlag getFeatureFlagPayload reloadFeatureFlags group updateEarlyAccessFeatureEnrollment getEarlyAccessFeatures getActiveMatchingSurveys getSurveys getNextSurveyStep onSessionId setPersonPropertiesForFlags"),e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);
    posthog.init("phc_vCVstSsgHMu7smLHSy77kCojnpKxgXgUMHFA4imBp4Re", {
      api_host: "https://us.i.posthog.com",
      capture_pageview: true,
      capture_pageleave: true,
      person_profiles: "identified_only",
    });
  }

  document.addEventListener("click", function (e) {
    var el = e.target.closest && e.target.closest('a[href*="whatsapp"], a[href^="tel:"]');
    if (!el || !window.posthog) return;
    var label = (el.getAttribute("data-rv") || el.innerText || "").trim().slice(0, 60) || "whatsapp_cta";
    posthog.capture(el.href.indexOf("tel:") === 0 ? "call_click" : "whatsapp_click", { label: label, page: location.pathname });
  });

  function ready(fn) { document.readyState !== "loading" ? fn() : document.addEventListener("DOMContentLoaded", fn); }

  ready(function () {
    var isArticle = /^\/blog\/[^\/]+\.html$/.test(location.pathname);
    var title = (document.querySelector("h1") || {}).textContent || document.title;
    var msg = isArticle
      ? "Hi, I read \"" + title.trim().slice(0, 80) + "\" on your website and would like a free portfolio review."
      : "Hi, I came from realvalueportfolio.com and I'd like a free portfolio review.";

    var css = document.createElement("style");
    css.textContent =
      ".rv-wa{position:fixed;right:18px;bottom:18px;z-index:9999;display:flex;align-items:center;gap:10px;" +
      "background:#1a6645;color:#fff;text-decoration:none;font:600 15px/1 'DM Sans',sans-serif;padding:14px 18px;" +
      "border-radius:999px;box-shadow:0 8px 24px rgba(0,0,0,.18)}" +
      ".rv-wa svg{width:22px;height:22px;flex:none}" +
      "@media(max-width:560px){.rv-wa span{display:none}.rv-wa{padding:14px}}" +
      ".rv-mid{border:1px solid #d6e7dd;background:#f4f9f6;border-radius:12px;padding:18px 20px;margin:0 0 32px;" +
      "display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap}" +
      ".rv-mid p{margin:0;font-size:16px}.rv-mid a{background:#1a6645;color:#fff;text-decoration:none;font-weight:600;" +
      "padding:10px 16px;border-radius:8px;white-space:nowrap}";
    document.head.appendChild(css);

    var icon = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.9 11.9 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.2c0-.1-.2-.2-.4-.3z"/></svg>';
    if (!document.querySelector(".rv-wa")) {
      var a = document.createElement("a");
      a.className = "rv-wa"; a.href = WA + encodeURIComponent(msg); a.target = "_blank"; a.rel = "noopener";
      a.setAttribute("data-rv", isArticle ? "article_float" : "page_float");
      a.setAttribute("aria-label", "Free portfolio review on WhatsApp");
      a.innerHTML = icon + "<span>Free portfolio review</span>";
      document.body.appendChild(a);
    }

    // Article bottom CTAs used to link to /#contact (an extra page, and untracked).
    // Send them straight to WhatsApp with a message that names the article.
    if (isArticle) {
      document.querySelectorAll('.cta a[href*="#contact"]').forEach(function (b) {
        b.href = WA + encodeURIComponent(msg);
        b.target = "_blank"; b.rel = "noopener";
        b.setAttribute("data-rv", "article_bottom");
      });
    }

    var ans = isArticle && document.querySelector(".answer");
    if (ans && !document.querySelector(".rv-mid")) {
      var box = document.createElement("div");
      box.className = "rv-mid";
      box.innerHTML = "<p><strong>Want this worked out for your own money?</strong> Send us your goal on WhatsApp. Free review, no obligation.</p>" +
        '<a target="_blank" rel="noopener" data-rv="article_mid" href="' + WA + encodeURIComponent(msg) + '">Chat on WhatsApp</a>';
      ans.parentNode.insertBefore(box, ans.nextSibling);
    }

    // CTA exposure: log each placement once when it is actually seen, so clicks
    // can be read as a rate per placement (cta_view -> whatsapp_click by label).
    if (window.IntersectionObserver && window.posthog) {
      var seen = {};
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (!en.isIntersecting) return;
          var label = en.target.getAttribute("data-rv") || "cta";
          io.unobserve(en.target);
          if (seen[label]) return;
          seen[label] = 1;
          posthog.capture("cta_view", { label: label, page: location.pathname });
        });
      }, { threshold: 0.6 });
      document.querySelectorAll('a[data-rv]').forEach(function (el) {
        if (el.className !== "rv-wa") io.observe(el);
      });
    }
  });
})();
