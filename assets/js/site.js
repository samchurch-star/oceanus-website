/* Oceanus Plumbing & Drain — site behaviour
   - GA4 click tracking: every tel: link fires "ClickToCall", every mailto: link fires "ClickToEmail"
     (exact event names kept from the current site setup).
   - Mobile menu toggle.
   - Schedule Service form: redirects to /thank-you after submit. */
(function () {
  "use strict";

  function track(name, params) {
    if (typeof window.gtag === "function") {
      window.gtag("event", name, params);
    }
  }

  // Delegated listener so every tel:/mailto: link on the page is covered,
  // including ones added later.
  document.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a[href]") : null;
    if (!a) return;
    var href = (a.getAttribute("href") || "").trim().toLowerCase();
    var params = { link_url: a.getAttribute("href"), link_text: (a.textContent || "").trim().slice(0, 100), page_path: location.pathname };
    if (href.indexOf("tel:") === 0) track("ClickToCall", params);
    else if (href.indexOf("mailto:") === 0) track("ClickToEmail", params);
  }, true);

  // Pages without the Schedule Service form send "#schedule" links to the contact page's form.
  if (!document.getElementById("schedule")) {
    document.querySelectorAll('a[href="#schedule"]').forEach(function (a) { a.setAttribute("href", "/contact#schedule"); });
  }

  // Homepage hero video (same clip as the live site). Only loaded on wider screens, and not for
  // reduced-motion or data-saver users; everyone else sees the poster frame.
  var vid = document.querySelector("video.hero-video[data-src]");
  if (vid) {
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var saver = navigator.connection && navigator.connection.saveData;
    if (!reduce && !saver && window.innerWidth >= 768) {
      vid.src = vid.getAttribute("data-src");
      vid.play && vid.play().catch(function () {});
    }
  }

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // "Why Northeast Ohio Trusts Oceanus": the tentacle arms burst out of the pipe as the section
  // scrolls into view, then sway a little with scroll speed and position.
  var arms = document.querySelector(".t-arms");
  if (arms && !reduceMotion) {
    var box = arms.parentNode, lastY = window.scrollY, vel = 0, cur = { s: .3, r: -24, x: 40 }, running = false;
    var target = function () {
      var r = box.getBoundingClientRect(), vh = window.innerHeight;
      var p = Math.min(1, Math.max(0, (vh - r.top) / (vh * .75)));      // 0 below the fold -> 1 well in view
      var e = 1 - Math.pow(1 - p, 3);
      var sway = Math.sin(window.scrollY / 140) * 3;                    // slow drift tied to scroll position
      return { s: .3 + .7 * e, r: -24 * (1 - e) + sway + Math.max(-6, Math.min(6, vel * .35)), x: 40 * (1 - e) };
    };
    var tick = function () {
      var t = target();
      cur.s += (t.s - cur.s) * .12; cur.r += (t.r - cur.r) * .1; cur.x += (t.x - cur.x) * .12;
      vel *= .9;
      arms.style.transform = "translateX(" + cur.x.toFixed(2) + "%) rotate(" + cur.r.toFixed(2) + "deg) scale(" + cur.s.toFixed(3) + ")";
      if (Math.abs(t.s - cur.s) > .001 || Math.abs(t.r - cur.r) > .02 || Math.abs(vel) > .05) requestAnimationFrame(tick);
      else running = false;
    };
    var kick = function () { if (!running) { running = true; requestAnimationFrame(tick); } };
    window.addEventListener("scroll", function () { var y = window.scrollY; vel += (y - lastY) * .3; lastY = y; kick(); }, { passive: true });
    window.addEventListener("resize", kick);
    kick();
  }

  // Service-area map: Leaflet (vendored) loads only when the map scrolls near view.
  var mapEl = document.querySelector(".area-map[data-pins]");
  if (mapEl && "IntersectionObserver" in window) {
    var load = function (src, css) {
      return new Promise(function (ok, bad) {
        var el = document.createElement(css ? "link" : "script");
        if (css) { el.rel = "stylesheet"; el.href = src; } else { el.src = src; }
        el.onload = ok; el.onerror = bad; document.head.appendChild(el);
      });
    };
    var esc = function (t) { var d = document.createElement("div"); d.textContent = t; return d.innerHTML; };
    var initMap = function () {
      var pins = JSON.parse(mapEl.getAttribute("data-pins"));
      var current = mapEl.getAttribute("data-current");
      mapEl.innerHTML = "";
      var map = L.map(mapEl, { scrollWheelZoom: false, dragging: !L.Browser.mobile, zoomControl: true, attributionControl: true }); // one-finger drags keep scrolling the page on phones
      // TODO(launch): OSM's public tiles are fine for a sandbox/low traffic; for production pick a tile
      // provider with an API key (e.g. MapTiler or Stadia) per the OSM tile usage policy.
      L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 18, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      }).addTo(map);
      var svg = '<svg viewBox="0 0 40 52" aria-hidden="true"><path class="pin-body" d="M20 0C9 0 0 8.8 0 19.7 0 34.5 20 52 20 52s20-17.5 20-32.3C40 8.8 31 0 20 0z"/><circle class="pin-dot" cx="20" cy="19.5" r="7.5"/></svg>';
      var byName = {}, bounds = [];
      pins.forEach(function (p, i) {
        var icon = L.divIcon({ className: "oc-pin" + (p.name === current ? " is-current" : ""), html: svg.replace("<svg", '<svg style="--d:' + (i * .12) + 's"'), iconSize: [40, 52], iconAnchor: [20, 52], popupAnchor: [0, -46], tooltipAnchor: [16, -30] });
        var m = L.marker([p.lat, p.lng], { icon: icon, title: p.name + ", OH", riseOnHover: true }).addTo(map);
        // Label to the left when another town sits just east, so labels never cover a pin.
        var crowded = pins.some(function (q) { return q !== p && q.lng > p.lng && q.lng - p.lng < .15 && Math.abs(q.lat - p.lat) < .05; });
        m.bindTooltip(esc(p.name), { direction: crowded ? "left" : "right", offset: crowded ? [-32, 0] : [0, 0], className: "oc-label", permanent: true, opacity: 1 });
        m.bindPopup("<strong>" + esc(p.name) + ", OH</strong><a href=\"" + p.url + "\">Plumber in " + esc(p.name) + " &rarr;</a><a href=\"tel:" + mapEl.getAttribute("data-tel") + "\">Call " + esc(mapEl.getAttribute("data-phone")) + "</a>");
        byName[p.name] = m; bounds.push([p.lat, p.lng]);
      });
      map.fitBounds(bounds, { paddingTopLeft: [95, 90], paddingBottomRight: [110, 30] });
      // Hovering a town link lights up its pin, and the other way round.
      var links = document.querySelectorAll(".areas .area-links a[data-city]");
      links.forEach(function (a) {
        var m = byName[a.getAttribute("data-city")]; if (!m) return;
        var setHot = function (on) { var el = m.getElement(); if (el) el.classList.toggle("is-hot", on); a.classList.toggle("is-hot", on); };
        a.addEventListener("mouseenter", function () { setHot(true); });
        a.addEventListener("mouseleave", function () { setHot(false); });
        a.addEventListener("focus", function () { setHot(true); });
        a.addEventListener("blur", function () { setHot(false); });
        m.on("mouseover", function () { setHot(true); });
        m.on("mouseout", function () { setHot(false); });
      });
    };
    var io = new IntersectionObserver(function (entries) {
      if (!entries[0].isIntersecting) return;
      io.disconnect();
      Promise.all([load("/assets/vendor/leaflet/leaflet.css", true), load("/assets/vendor/leaflet/leaflet.js")])
        .then(initMap)
        .catch(function () { mapEl.querySelector(".map-fallback").textContent = "Map unavailable. Use the town links."; });
    }, { rootMargin: "300px" });
    io.observe(mapEl);
  }

  // Reviews carousel: duplicate each row once so the CSS animation loops seamlessly.
  // Speed is set from the row's width so every row drifts at the same ~40px/s.
  document.querySelectorAll(".rv-track").forEach(function (track) {
    if (reduceMotion) return;
    Array.prototype.slice.call(track.children).forEach(function (card) {
      var c = card.cloneNode(true); c.setAttribute("aria-hidden", "true"); track.appendChild(c);
    });
    var setDur = function () { track.style.setProperty("--rv-dur", Math.round(track.scrollWidth / 2 / 40) + "s"); };
    setDur(); window.addEventListener("load", setDur);
  });

  // About page: the mascot rides in from the right when it scrolls into view.
  var rider = document.querySelector(".mascot-ride");
  if (rider) {
    if (reduceMotion || !("IntersectionObserver" in window)) rider.classList.add("in");
    else {
      var rio = new IntersectionObserver(function (en) {
        if (en[0].isIntersecting) { rider.classList.add("in"); rio.disconnect(); }
      }, { threshold: .25 });
      rio.observe(rider.parentNode);  // the rider starts off-screen (clipped), so watch its column instead
    }
  }

  // Coupons: click to enlarge, then download (PNG), share, email or copy a link.
  var dlg = document.getElementById("coupon-dlg");
  if (dlg && typeof dlg.showModal === "function") {
    var big = dlg.querySelector(".coupon-big"), note = dlg.querySelector(".coupon-note"), noteText = note.textContent, cur = null;
    var svgUrl = function (c) { return "/assets/img/coupons/" + c.slug + ".svg"; };
    var pageUrl = function (c) { return location.origin + "/financing#coupon-" + c.slug; };
    var say = function (t) { note.textContent = t; setTimeout(function () { note.textContent = noteText; }, 3500); };
    var toPng = function (c) {  // render the coupon SVG to a 2x PNG
      return new Promise(function (ok, bad) {
        var im = new Image();
        im.onload = function () {
          var cv = document.createElement("canvas"); cv.width = 2000; cv.height = 1120;
          cv.getContext("2d").drawImage(im, 0, 0, 2000, 1120);
          cv.toBlob(function (b) { b ? ok(b) : bad(); }, "image/png");
        };
        im.onerror = bad; im.src = svgUrl(c);
      });
    };
    var open = function (btn) {
      cur = { slug: btn.getAttribute("data-coupon"), title: btn.getAttribute("data-title") };
      big.src = svgUrl(cur); big.alt = cur.title + " coupon from Oceanus Plumbing & Drain";
      dlg.querySelector("#coupon-dlg-h").textContent = cur.title + " coupon";
      dlg.querySelector('[data-act="email"]').href = "mailto:?subject=" + encodeURIComponent(cur.title + " — Oceanus Plumbing & Drain coupon") +
        "&body=" + encodeURIComponent("Here's a coupon from Oceanus Plumbing & Drain (Medina, OH): " + cur.title + ".\n\nView or download it: " + pageUrl(cur) + "\nCall 440-841-0021 to schedule.");
      if (history.replaceState) history.replaceState(null, "", "#coupon-" + cur.slug);
      dlg.showModal();
    };
    document.querySelectorAll(".coupon[data-coupon]").forEach(function (b) { b.addEventListener("click", function () { open(b); }); });
    dlg.addEventListener("click", function (ev) { if (ev.target === dlg) dlg.close(); });  // click on backdrop
    dlg.addEventListener("close", function () { if (history.replaceState) history.replaceState(null, "", location.pathname + "#coupons"); });
    dlg.querySelector('[data-act="download"]').addEventListener("click", function () {
      toPng(cur).then(function (blob) {
        var a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "oceanus-coupon-" + cur.slug + ".png";
        document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
      }).catch(function () { var a = document.createElement("a"); a.href = svgUrl(cur); a.download = "oceanus-coupon-" + cur.slug + ".svg"; a.click(); });
    });
    var copy = function () {
      var u = pageUrl(cur);
      (navigator.clipboard ? navigator.clipboard.writeText(u) : Promise.reject()).then(function () { say("Link copied. Paste it into a text or email."); })
        .catch(function () { window.prompt("Copy this link:", u); });
    };
    dlg.querySelector('[data-act="copy"]').addEventListener("click", copy);
    dlg.querySelector('[data-act="share"]').addEventListener("click", function () {
      var data = { title: cur.title + " — Oceanus Plumbing & Drain", text: cur.title + " coupon from Oceanus Plumbing & Drain. Call 440-841-0021.", url: pageUrl(cur) };
      if (!navigator.share) { copy(); return; }
      toPng(cur).then(function (blob) {
        var f = new File([blob], "oceanus-coupon-" + cur.slug + ".png", { type: "image/png" });
        if (navigator.canShare && navigator.canShare({ files: [f] })) data.files = [f];
      }).catch(function () {}).then(function () { return navigator.share(data); }).catch(function () {});
    });
    var m = location.hash.match(/^#coupon-([a-z0-9-]+)$/);
    if (m) { var b0 = document.querySelector('.coupon[data-coupon="' + m[1] + '"]'); if (b0) open(b0); }
  }

  // FAQ deep links: #faqs scrolls to the section; #faq-<question> opens and highlights that question
  function openFaqFromHash() {
    var h = decodeURIComponent(location.hash || "");
    if (h.indexOf("#faq-") !== 0) return;
    var d = document.getElementById(h.slice(1));
    if (!d || d.tagName !== "DETAILS") return;
    d.open = true;
    d.classList.add("faq-hit");
    setTimeout(function () { d.classList.remove("faq-hit"); }, 2400);
    var go = function () { d.scrollIntoView({ block: "center", behavior: "auto" }); };
    go();
    if (document.readyState !== "complete") window.addEventListener("load", function () { setTimeout(go, 50); });
    else setTimeout(go, 50);
  }
  openFaqFromHash();
  window.addEventListener("hashchange", openFaqFromHash);

  // Mobile menu
  var toggle = document.querySelector(".menu-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // Schedule Service form
  // TODO(form backend): set FORM_ENDPOINT to the real form handler (e.g. Netlify Forms, Formspree,
  // or the CRM webhook the current Duda form posts to). Until then the sandbox only redirects
  // to /thank-you and NOTHING is sent anywhere.
  var FORM_ENDPOINT = "";
  var THANK_YOU = "/thank-you";

  document.querySelectorAll("form.schedule-form").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      if (form.querySelector(".hp input") && form.querySelector(".hp input").value) return; // bot trap
      var btn = form.querySelector("button[type=submit]");
      if (btn) { btn.disabled = true; btn.textContent = "Sending…"; }
      var done = function () { window.location.href = THANK_YOU; };
      if (!FORM_ENDPOINT) { done(); return; }
      fetch(FORM_ENDPOINT, { method: "POST", body: new FormData(form) })
        .then(function (r) { if (!r.ok) throw new Error(r.status); done(); })
        .catch(function () {
          if (btn) { btn.disabled = false; btn.textContent = "Request Service"; }
          alert("Oops, there was an error sending your message. Please try again later or call 440-841-0021.");
        });
    });
  });
})();
