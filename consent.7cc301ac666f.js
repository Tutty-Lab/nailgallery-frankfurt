/* Nail Gallery – Cookie-Consent + Google Analytics + Google Ads Consent Mode (DSGVO-konform).
   GA wird ERST nach ausdrücklicher Einwilligung geladen.
   >>> Vor dem Live-Gang die echte Measurement-ID unten eintragen. <<< */
(function () {
  "use strict";

  var GA_ID = "G-ZLJGZTMZX0";           // Google-Analytics Measurement-ID (Nail Gallery)
  var KEY = "ng_cookie_consent";         // gespeicherter Wert: "accepted" | "rejected"

  function getChoice() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function setChoice(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  /* ---------- Google Analytics (nur bei Einwilligung) ---------- */
  function loadGA() {
    if (!GA_ID || GA_ID.indexOf("G-XXX") === 0) return;   // Platzhalter -> nichts laden
    if (window.__ngGaLoaded) return; window.__ngGaLoaded = true;
    var s = document.createElement("script");
    s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    function gtag() { dataLayer.push(arguments); }
    window.gtag = gtag;
    gtag("js", new Date());
    gtag("consent", "update", { analytics_storage: "granted", ad_storage: "granted",
      ad_user_data: "granted", ad_personalization: "granted" });
    gtag("config", GA_ID, { anonymize_ip: true });
  }

  /* Klicks auf Buchung, WhatsApp, Anruf und Route als GA4-Ereignis (nur nach Einwilligung, da gtag erst dann existiert) */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a || typeof window.gtag !== "function") return;
    var h = a.getAttribute("href"), ev = null;
    if (h.indexOf("booking.timmo") > -1) ev = "booking_click";
    else if (h.indexOf("wa.me") > -1) ev = "whatsapp_click";
    else if (h.indexOf("tel:") === 0) ev = "phone_click";
    else if (h.indexOf("google.com/maps") > -1) ev = "route_click";
    if (ev) window.gtag("event", ev, { link_url: h, page_path: location.pathname });
  }, true);

  /* ---------- Styles ---------- */
  var css =
  "#ng-cookie{position:fixed;left:0;right:0;bottom:0;z-index:9990;background:rgba(16,16,16,.97);" +
  "-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-top:1px solid rgba(255,255,255,.12);" +
  "transform:translateY(110%);transition:transform .5s cubic-bezier(.16,.8,.24,1)}" +
  "#ng-cookie.show{transform:translateY(0)}" +
  "#ng-cookie .ngc-inner{max-width:1100px;margin:0 auto;padding:1.15rem clamp(1.3rem,5vw,3.4rem);" +
  "display:flex;align-items:center;gap:1.4rem;flex-wrap:wrap;justify-content:space-between}" +
  "#ng-cookie .ngc-text{flex:1 1 340px;font-family:'Plus Jakarta Sans',sans-serif;font-weight:300;" +
  "font-size:.9rem;line-height:1.6;color:rgba(255,255,255,.8)}" +
  "#ng-cookie .ngc-text a{color:#BDBDBD;text-decoration:underline}" +
  "#ng-cookie .ngc-actions{display:flex;gap:.7rem;flex-wrap:wrap}" +
  "#ng-cookie .ngc-btn{font-family:'Inter',sans-serif;font-weight:600;font-size:.78rem;letter-spacing:.04em;" +
  "padding:.72rem 1.4rem;border-radius:6px;cursor:pointer;border:1px solid transparent;transition:all .25s ease}" +
  "#ng-cookie .ngc-decline{background:transparent;color:#FFFFFF;border-color:rgba(255,255,255,.45)}" +
  "#ng-cookie .ngc-decline:hover{background:rgba(255,255,255,.1)}" +
  "#ng-cookie .ngc-accept{background:#111111;color:#fff}" +
  "#ng-cookie .ngc-accept:hover{background:#2a2a2a}" +
  "@media(max-width:600px){#ng-cookie .ngc-actions{width:100%}#ng-cookie .ngc-btn{flex:1 1 auto;text-align:center}}";

  function injectStyle() {
    var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
  }

  /* ---------- Banner ---------- */
  function buildBanner() {
    var b = document.createElement("div");
    b.id = "ng-cookie"; b.setAttribute("role", "dialog");
    var en = (document.documentElement.lang || "").indexOf("en") === 0;
    var base = /\/en\//.test(location.pathname) ? "../" : "";
    b.setAttribute("aria-live", "polite"); b.setAttribute("aria-label", en ? "Cookie notice" : "Cookie-Hinweis");
    b.innerHTML =
      '<div class="ngc-inner">' +
      (en
        ? '<p class="ngc-text">We use cookies that are necessary to run this website and &ndash; only with your ' +
          'consent &ndash; Google Analytics, Google Ads conversion tracking and the Google Maps map to improve our offer ' +
          'and measure our advertising. More in our ' +
          '<a href="' + base + 'datenschutz.html">privacy policy</a> (German).</p>'
        : '<p class="ngc-text">Wir verwenden notwendige Cookies f&uuml;r den Betrieb der Website und &ndash; nur mit deiner ' +
          'Einwilligung &ndash; Google Analytics, Google Ads Conversion-Tracking und die Google-Maps-Karte, um unser Angebot zu verbessern ' +
          'und den Erfolg unserer Werbung zu messen. Mehr dazu in der ' +
          '<a href="' + base + 'datenschutz.html">Datenschutzerkl&auml;rung</a>.</p>') +
      '<div class="ngc-actions">' +
      '<button type="button" class="ngc-btn ngc-decline">' + (en ? "Necessary only" : "Nur notwendige") + '</button>' +
      '<button type="button" class="ngc-btn ngc-accept">' + (en ? "Accept all" : "Alle akzeptieren") + '</button>' +
      '</div></div>';
    document.body.appendChild(b);
    b.querySelector(".ngc-accept").addEventListener("click", function () { accept(); });
    b.querySelector(".ngc-decline").addEventListener("click", function () { decline(); });
    requestAnimationFrame(function () { b.classList.add("show"); });
    return b;
  }

  var bannerEl = null;
  function openBanner() { if (!bannerEl) bannerEl = buildBanner(); else { bannerEl.classList.add("show"); } }
  function closeBanner() { if (bannerEl) bannerEl.classList.remove("show"); }

  function accept() {
    setChoice("accepted"); loadGA(); closeBanner();
    // Seiten mit Google-Karte laden sie jetzt ohne weiteren Klick.
    try { document.dispatchEvent(new Event("ng:consent-accepted")); } catch (e) {}
  }
  function decline() {
    setChoice("rejected");
    // Widerruf: bereits erteilte Einwilligung sofort zuruecknehmen (Google Consent Mode).
    if (typeof window.gtag === "function") {
      window.gtag("consent", "update", { analytics_storage: "denied", ad_storage: "denied",
        ad_user_data: "denied", ad_personalization: "denied" });
    }
    closeBanner();
  }

  window.ngCookieSettings = openBanner;   // Für Links, z.B. im Footer

  /* ---------- Init ---------- */
  function showBannerWhenReady() {
    // Warten, bis der Intro-Loader (falls vorhanden) verschwunden ist.
    var tries = 0;
    (function wait() {
      var loader = document.getElementById("ng-loader");
      if (!loader || tries > 30) { bannerEl = buildBanner(); return; }
      tries++; setTimeout(wait, 200);
    })();
  }

  function init() {
    injectStyle();
    var c = getChoice();
    if (c === "accepted") { loadGA(); }
    else { showBannerWhenReady(); }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
