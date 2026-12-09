#!/usr/bin/env python3
"""Static site builder for the Oceanus Plumbing & Drain rebuild (sandbox).

Usage:  python3 build.py        -> writes the site to ./public

Content rules: every fact below comes from the live site (oceanusohio.com, read Dec 2026).
Anything unknown is left as a visible TODO instead of being invented.
"""
import csv, html, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "public"
DOMAIN = "https://www.oceanusohio.com"
GA_ID = "G-PQZFRCXT3E"

BIZ = {
    "name": "Oceanus Plumbing & Drain",
    "short": "Oceanus Plumbing",
    "phone": "440-841-0021",
    "tel": "+14408410021",
    "email": "support@oceanusohio.com",
    "street": "2351 Pearl Rd #103",
    "city": "Medina", "region": "OH", "zip": "44256",
    "license": "OH License #50781",
    "rating": "4.9", "reviews": "200+",
    "google_reviews_url": "https://share.google/oyiVpvHxV2IbreAm9",
    "facebook": "https://facebook.com/OceanusPlumbing",
    "yelp": "https://yelp.com/biz/oceanus-plumbing-and-drain-medina",
    "btn": "https://www.btnrestoration.com/",
}
CITIES = ["Medina", "Brunswick", "Wadsworth", "Strongsville", "Hinckley"]

def slug(s): return s.lower().replace(" ", "-")
def e(s): return html.escape(s, quote=True)

# ---------------------------------------------------------------- site map (planned)
# Full planned information architecture. `built=True` pages exist in this phase.
SERVICES = [
    {"name": "Sump Pumps", "url": "/services/sump-pumps", "children": [
        ("Sump Pump Repair", "/services/sump-pumps/sump-pump-repair"),
        ("Sump Pump Installation", "/services/sump-pumps/sump-pump-installation")]},
    {"name": "Water Heaters", "url": "/services/water-heaters", "children": [
        ("Water Heater Repair", "/services/water-heaters/water-heater-repair"),
        ("Water Heater Replacement", "/services/water-heaters/water-heater-replacement"),
        ("Tankless Water Heaters", "/services/water-heaters/tankless-water-heaters")]},
    {"name": "Sewer Services", "url": "/services/sewer", "children": [
        ("Sewer Line Repair", "/services/sewer/sewer-line-repair"),
        ("Sewer Line Installation", "/services/sewer/sewer-line-installation"),
        ("Sewer Excavation", "/services/sewer/sewer-excavation")]},
    {"name": "Drain Services", "url": "/services/drains", "children": [
        ("Drain Cleaning", "/services/drains/drain-cleaning"),
        ("Hydro-Jetting", "/services/drains/hydro-jetting")]},
    {"name": "Emergency Plumbing", "url": "/services/emergency-plumbing", "children": []},
    {"name": "Leak Detection & Repair", "url": "/services/leak-detection-repair", "children": []},
    {"name": "Backflow Testing", "url": "/services/backflow-testing", "children": []},
    {"name": "Water Line Repair", "url": "/services/water-line-repair", "children": []},
    {"name": "Commercial Plumbing", "url": "/services/commercial-plumbing", "children": []},
    {"name": "Faucet Repair", "url": "/services/faucet-repair", "children": []},
    {"name": "Toilet Repair", "url": "/services/toilet-repair", "children": []},
    {"name": "Garbage Disposal Repair", "url": "/services/garbage-disposal-repair", "children": []},
]
ABOUT_MENU = [("About", "/about"), ("Team", "/team"), ("Partners", "/partners"), ("Blog", "/blog"),
              ("FAQs", "/faqs"), ("Financing", "/financing")]
AREA_URLS = [(c, f"/service-areas/{slug(c)}") for c in CITIES]
FORM_SERVICES = ["Sump Pump Repair / Installation", "Water Heater Repair / Replacement", "Tankless Water Heater",
                 "Sewer Line Repair / Installation", "Sewer Excavation", "Drain Cleaning", "Hydro-Jetting",
                 "Sewer Camera Inspection", "Emergency Plumbing", "Leak Detection & Repair", "Backflow Testing",
                 "Water Line Repair", "Commercial Plumbing", "Faucet Repair / Installation",
                 "Toilet Repair / Installation", "Garbage Disposal Repair / Installation", "Other"]

# Real customer reviews, quoted on the business's own blog post
# "/200-google-reviews-and-a-4-9-star-rating-thank-you-medina-county" (Dec 1, 2026).
REVIEWS = [
    ("I highly recommend Oceanus. They responded quickly and gave me a fair price. Sam fixed my leaking spigot the same day and was great to work with!", "Jenna Ogden"),
    ("I requested service on Sunday and Sam came to find an intermittent leak under my sink on Monday. He was extremely nice and answered all my questions. I will happily refer him.", "Frances Frame"),
    ("John was super! He carefully and diligently jetted numerous roots from our main sewer line and did not stop at the major point of issue. He used camera and jet throughout the entire system… Very highly recommend.", "Kevin Stoll"),
]

# All 5-star reviews with text shown by the live site's review widget (captured 2026-12-09, see content/reviews.json).
REVIEW_DATA = json.load(open(ROOT / "content" / "reviews.json", encoding="utf-8"))
REVIEW_SRC = {"G": "Google", "T": "Thumbtack", "F": "Facebook"}

# Real Oceanus photos from the live site (crew on site, vans, job work).
GALLERY = [
    ("p2150993.jpg", "The Oceanus Plumbing & Drain crew with their service vans"),
    ("p2070628.jpg", "Oceanus plumber working on a job site"),
    ("hydro-jetting-action.jpg", "Oceanus technician hydrojetting a sewer line"),
    ("p2070276.jpg", "Oceanus crew member at work"),
    ("header-images-a87b6caf.jpg", "Oceanus Plumbing & Drain service van"),
    ("p2070345.jpg", "Oceanus plumber on a residential job"),
    ("p2070723.jpg", "Oceanus crew on site"),
    ("water-line-repair-section-2.jpg", "Water line repair by Oceanus Plumbing & Drain"),
    ("p2070693.jpg", "Oceanus technician on the job"),
    ("p2070555.jpg", "Oceanus plumber on site"),
    ("sewer-repair-section-2.jpg", "Sewer repair excavation by Oceanus"),
    ("p2070284.jpg", "Oceanus crew member working"),
]

# Live-style photo headers: longest matching path prefix wins.
HERO_IMG = [
    ("/services/drains/hydro-jetting", "hydro-jetting-action.jpg"), ("/services/drains", "hydrojetting.jpg"),
    ("/services/sewer", "sewer-repair-section-2.jpg"), ("/services/water-heaters", "water-heater-section-2.jpg"),
    ("/services/sump-pumps", "p2070628.jpg"), ("/services/commercial-plumbing", "commercial-plumbing-section-1.jpg"),
    ("/services/water-line-repair", "water-line-repair-section-2.jpg"), ("/services/garbage-disposal-repair", "garbage-disposal-section-2.jpg"),
    ("/services/faucet-repair", "faucet-repair-section-2.jpg"), ("/services/backflow-testing", "commercial-plumbing-section-2.jpg"),
    ("/services/emergency-plumbing", "p2070723.jpg"), ("/services/leak-detection-repair", "p2070345.jpg"),
    ("/services/toilet-repair", "p2070693.jpg"), ("/services", "services-header-1.jpg"),
    ("/about", "header-images-1.jpg"), ("/team", "p2150993.jpg"), ("/partners", "partners.jpg"),
    ("/financing", "financing-header.jpg"), ("/contact", "contact-us-header-0c9cb848.jpg"),
    ("/service-areas", "header-images-a87b6caf.jpg"), ("/faqs", "p2070276.jpg"), ("/blog", "p2070555.jpg"),
]

PAGES = []  # (path, priority) registry for sitemap
FAQ_COUNTS = {}  # path -> number of FAQs on that page (filled by write_page)

# ---------------------------------------------------------------- icons
PHONE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'

# Simple 24px glyphs for the live site's round icon badges (navy / light-blue circles).
ICONS = {
    "phone": PHONE_SVG.split('d="')[1].split('"')[0],
    "dollar": "M11.8 10.9c-2.27-.59-3-1.2-3-2.15 0-1.09 1.01-1.85 2.7-1.85 1.78 0 2.44.85 2.5 2.1h2.21c-.07-1.72-1.12-3.3-3.21-3.81V3h-3v2.16c-1.94.42-3.5 1.68-3.5 3.61 0 2.31 1.91 3.46 4.7 4.13 2.5.6 3 1.48 3 2.41 0 .69-.49 1.79-2.7 1.79-2.06 0-2.87-.92-2.98-2.1h-2.2c.12 2.19 1.76 3.42 3.68 3.83V21h3v-2.15c1.95-.37 3.5-1.5 3.5-3.55 0-2.84-2.43-3.81-4.7-4.4z",
    "star": "M12 17.27 18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z",
    "wrench": "M22.7 19l-9.1-9.1c.9-2.3.4-5-1.5-6.9-2-2-5-2.4-7.4-1.3L9 6 6 9 1.6 4.7C.4 7.1.9 10.1 2.9 12.1c1.9 1.9 4.6 2.4 6.9 1.5l9.1 9.1c.4.4 1 .4 1.4 0l2.3-2.3c.5-.4.5-1.1.1-1.4z",
    "drop": "M12 2.7c-.3 0-.6.1-.8.4C9 6 6 10.4 6 14a6 6 0 0 0 12 0c0-3.6-3-8-5.2-10.9-.2-.3-.5-.4-.8-.4z",
    "search": "M15.5 14h-.79l-.28-.27A6.47 6.47 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z",
    "clipboard": "M19 3h-4.18C14.4 1.84 13.3 1 12 1s-2.4.84-2.82 2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-7 0c.55 0 1 .45 1 1s-.45 1-1 1-1-.45-1-1 .45-1 1-1zm2 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z",
    "thumb": "M1 21h4V9H1v12zm22-11c0-1.1-.9-2-2-2h-6.31l.95-4.57.03-.32c0-.41-.17-.79-.44-1.06L14.17 1 7.59 7.59C7.22 7.95 7 8.45 7 9v10c0 1.1.9 2 2 2h9c.83 0 1.54-.5 1.84-1.22l3.02-7.05c.09-.23.14-.47.14-.73v-2z",
    "shield": "M12 1 3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5l-9-4zm-2 16-4-4 1.41-1.41L10 14.17l6.59-6.59L18 9l-8 8z",
    "people": "M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z",
    "clock": "M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67z",
    "card": "M20 4H4c-1.11 0-1.99.89-1.99 2L2 18c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V6c0-1.11-.89-2-2-2zm0 14H4v-6h16v6zm0-10H4V6h16v2z",
    "check": "M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z",
    "home": "M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z",
    "mail": "M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4-8 5-8-5V6l8 5 8-5v2z",
    "pin": "M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5a2.5 2.5 0 0 1 0-5 2.5 2.5 0 0 1 0 5z",
}
ICON_RULES = [  # first keyword hit wins
    (("price", "pricing", "saving", "cost", "coupon", "affordable", "quote"), "dollar"),
    (("review", "5-star", "star"), "star"),
    (("financ", "payment", "pay "), "card"),
    (("backflow", "certif", "licens", "warrant", "code", "permit", "safe"), "shield"),
    (("restor", "partner", "team", "crew", "local"), "people"),
    (("emergency", "24/7", "fast", "same-day", "schedule", "arrival", "window"), "clock"),
    (("diagnos", "inspect", "camera", "locate", "assess", "detect", "find"), "search"),
    (("touch", "call", "contact", "book"), "phone"),
    (("clean", "hydro", "jet", "drain", "water", "flush", "leak", "test"), "drop"),
    (("follow", "5-star service", "satisf"), "thumb"),
    (("plan", "recommend", "options", "submit", "approve", "estimate"), "clipboard"),
    (("repair", "install", "replace", "specialist", "master", "solution", "fix", "upgrade", "excavat", "dig"), "wrench"),
]
def icon(name, cls="ico"):
    return f'<span class="{cls}" aria-hidden="true"><svg viewBox="0 0 24 24"><path fill="currentColor" d="{ICONS[name]}"/></svg></span>'
def icon_for(title):
    t = title.lower()
    for keys, name in ICON_RULES:
        if any(k in t for k in keys):
            return name
    return "check"

# Real job photos from the live homepage service cards (downloaded from the Duda CDN).
SVC_IMG = {
    "/services/drains": "hydrojetting.jpg", "/services/drains/hydro-jetting": "hydrojetting.jpg",
    "/services/water-heaters": "waterheater.jpg", "/services/sewer": "sewer.jpg",
    "/services/garbage-disposal-repair": "disposal.jpg", "/services/water-line-repair": "waterline.jpg",
    "/services/commercial-plumbing": "commercialplumbing.jpg",
}

def call_btn(label=None, cls="btn btn-call"):
    if not cls:  # plain inline text link
        return f'<a href="tel:{BIZ["tel"]}">{e(label or BIZ["phone"])}</a>'
    return f'<a class="{cls}" href="tel:{BIZ["tel"]}">{PHONE_SVG}{e(label or "Call " + BIZ["phone"])}</a>'

def email_link(cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="mailto:{BIZ["email"]}">{BIZ["email"]}</a>'

# ---------------------------------------------------------------- JSON-LD
def ld_business():
    return {
        "@context": "https://schema.org", "@type": "Plumber", "@id": f"{DOMAIN}/#business",
        "name": BIZ["name"], "url": DOMAIN + "/", "telephone": BIZ["tel"], "email": BIZ["email"],
        "logo": f"{DOMAIN}/assets/img/logo-blue.png", "image": f"{DOMAIN}/assets/img/hero.png",
        "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"], "addressLocality": BIZ["city"],
                    "addressRegion": BIZ["region"], "postalCode": BIZ["zip"], "addressCountry": "US"},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "00:00", "closes": "23:59"}],
        "areaServed": [{"@type": "City", "name": f"{c}, OH"} for c in CITIES],
        "sameAs": [BIZ["facebook"], BIZ["yelp"]],
        # TODO(aggregateRating): add exact ratingValue + reviewCount from the Google Business Profile
        # (the site only states "4.9 stars, 200+ reviews"; schema needs an exact count).
    }

def ld_breadcrumbs(trail):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + (u if u != "/" else "/")}
        for i, (n, u) in enumerate(trail)]}

SOCIAL_SVG = {
    "Facebook": '<path d="M13.4 21v-7.6h2.6l.4-3h-3V8.5c0-.9.3-1.5 1.5-1.5h1.6V4.3c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.7v3h2.6V21z"/>',
    "Google": '<path d="M20.6 10.2h-8.4v3.5h4.8c-.4 2.2-2.3 3.5-4.8 3.5a5.3 5.3 0 1 1 3.4-9.3l2.6-2.6A9 9 0 1 0 12.2 21c4.5 0 8.6-3.3 8.6-9 0-.6-.1-1.2-.2-1.8z"/>',
    "Thumbtack": '<path d="M5 3.5h14v4.2h-4.9V17l-2.1 3.5L9.9 17V7.7H5z"/>',
    "Yelp": '<path d="M10.6 3.2c.6-.3 2.6.3 3 .9.2.3.2.6.1 1l-1.8 6.5c-.2.8-1.3.9-1.7.2L6.9 6.6c-.3-.5-.1-1.1.4-1.4.9-.7 2.3-1.5 3.3-2zM5.4 10.8l4.2 1.4c.8.3.8 1.4 0 1.7l-4.2 1.5c-.5.2-1.1-.1-1.2-.7-.2-1-.2-2.1 0-3.2.1-.6.7-.9 1.2-.7zm1.3 7.8 3.2-3.4c.6-.6 1.6-.2 1.6.6l.1 4.5c0 .6-.5 1-1 1-1.1-.2-2.2-.7-3.1-1.3-.5-.4-.5-1-.8-1.4zm7.8-1.9-1.4-4.2c-.3-.8.6-1.5 1.3-1.1l3.9 2.2c.5.3.6.9.4 1.4-.5.9-1.2 1.8-2.1 2.4-.5.3-1.2.1-1.4-.4l-.7-.3zm1.2-6.6-3.8 1.2c-.8.3-1.5-.6-1.1-1.3l2.3-3.8c.3-.5.9-.6 1.4-.3.9.6 1.7 1.4 2.2 2.4.3.6 0 1.1-.6 1.3z"/>',
}

def social_icons(cls="social"):
    links = [("Facebook", BIZ["facebook"]), ("Google", BIZ["google_reviews_url"]), ("Yelp", BIZ["yelp"])]
    return f'<ul class="{cls}">' + "".join(
        f'<li><a href="{u}" rel="noopener" target="_blank" aria-label="Oceanus Plumbing &amp; Drain on {n}" title="{n}">'
        f'<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="currentColor">{SOCIAL_SVG[n]}</svg></a></li>'
        for n, u in links) + "</ul>"

def review_sources(o):
    """Per-platform ratings as brand icons. Thumbtack has no confirmed Oceanus profile URL yet (TODO), so it isn't linked."""
    srcs = [("Google", o["google"], BIZ["google_reviews_url"]), ("Facebook", o["facebook"], BIZ["facebook"]), ("Thumbtack", o["thumbtack"], None)]
    out = []
    for n, r, u in srcs:
        inner = (f'<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="currentColor">{SOCIAL_SVG[n]}</svg>'
                 f'<span class="rs-name">{n}</span><span class="rs-rate">★ {r}</span>')
        out.append(f'<li><a href="{u}" rel="noopener" target="_blank" aria-label="{n} reviews: {r} stars">{inner}</a></li>' if u
                   else f'<li><span class="rs-static" aria-label="{n} reviews: {r} stars">{inner}</span></li>')
    return '<ul class="rv-sources">' + "".join(out) + "</ul>"

def ld_faq(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def ld_service(name, url, desc):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "serviceType": name,
            "url": DOMAIN + url, "description": desc, "provider": {"@id": f"{DOMAIN}/#business"},
            "areaServed": [{"@type": "City", "name": f"{c}, OH"} for c in CITIES]}

# ---------------------------------------------------------------- layout
def head(title, desc, path, noindex=False, ld=()):
    canonical = DOMAIN + (path if path != "/" else "/")
    robots = "noindex, nofollow" if noindex else "index, follow"
    ld_html = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(BIZ['name'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{DOMAIN}/assets/img/hero.png">
<link rel="icon" href="/assets/img/logo-blue.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Alegreya:ital,wght@0,500;0,700;0,800;1,500&family=Barlow:wght@400;500;600&family=SN+Pro:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css">
<!-- Google tag (gtag.js) — GA4 {GA_ID} -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>
{ld_html}
<script>/* 4K/1440p screens: scale the whole layout so it keeps 1920px (1080p) proportions */(function(){{var d=document.documentElement;d.classList.add("js");function f(){{var w=window.innerWidth;d.style.zoom=w>1920?(w/1920).toFixed(4):"";}}f();addEventListener("resize",f);}})();</script>
<script>try{{if(!localStorage.getItem("oc_intro")&&!matchMedia("(prefers-reduced-motion: reduce)").matches){{var d=document.documentElement;d.classList.add("intro");localStorage.setItem("oc_intro","1");setTimeout(function(){{d.classList.remove("intro")}},2800)}}}}catch(e){{}}</script>
</head>
<body>
<div class="intro-water" aria-hidden="true"><div class="iw-fill"><svg class="iw-wave iw-wave-back" viewBox="0 0 1440 80" preserveAspectRatio="none"><path d="M0 40 C180 0 360 0 540 40 S900 80 1080 40 1260 0 1440 40 V80 H0Z"/></svg><svg class="iw-wave" viewBox="0 0 1440 80" preserveAspectRatio="none"><path d="M0 40 C180 0 360 0 540 40 S900 80 1080 40 1260 0 1440 40 V80 H0Z"/></svg><span class="iw-bubble"></span><span class="iw-bubble"></span><span class="iw-bubble"></span><span class="iw-bubble"></span></div><img class="iw-logo" src="/assets/img/logo.svg" alt="" width="180" height="180"></div>
<a class="skip" href="#main">Skip to content</a>
"""

def nav(path):
    def a(label, url):
        cur = ' aria-current="page"' if url == path else ""
        return f'<a href="{url}"{cur}>{e(label)}</a>'
    svc = ['<li>' + a("All Services", "/services") + '</li>']
    for s in SERVICES:
        svc.append('<li>' + a(s["name"], s["url"]) + '</li>')
        for n, u in s["children"]:
            svc.append('<li class="sub-indent">' + a(n, u) + '</li>')
    about = "".join(f'<li>{a(n, u)}</li>' for n, u in ABOUT_MENU)
    areas = "".join(f'<li>{a(n, u)}</li>' for n, u in [("All Service Areas", "/service-areas")] + AREA_URLS)
    return f"""<div class="topbar"><div class="wrap">
<p>Plumbing Problems Can’t Wait. <strong>For Immediate Assistance please call {call_btn(BIZ['phone'], cls='')}</strong></p>
</div></div>
<header class="site-header"><div class="wrap">
<a class="brand" href="/"><img src="/assets/img/logo-blue.png" alt="Oceanus Plumbing &amp; Drain home" width="72" height="72"></a>
<button class="menu-toggle" aria-expanded="false" aria-controls="site-nav">Menu</button>
<nav id="site-nav" class="nav" aria-label="Main">
<ul>
<li>{a("Services", "/services")}<ul class="sub">{''.join(svc)}</ul></li>
<li>{a("About", "/about")}<ul class="sub">{about}</ul></li>
<li>{a("Service Areas", "/service-areas")}<ul class="sub">{areas}</ul></li>
<li>{a("Financing", "/financing")}</li>
<li>{a("Contact", "/contact")}</li>
</ul>
</nav>
<div class="header-cta"><a class="btn btn-primary" href="#schedule">Schedule A Service</a></div>
</div></header>
"""

def crumbs(trail):
    items = []
    for i, (n, u) in enumerate(trail):
        if i == len(trail) - 1:
            items.append(f'<li><span aria-current="page">{e(n)}</span></li>')
        else:
            items.append(f'<li><a href="{u}">{e(n)}</a></li>')
    return f'<nav class="crumbs" aria-label="Breadcrumb"><div class="wrap"><ol>{"".join(items)}</ol></div></nav>'

PAYMENTS = [("1.svg", "Mastercard"), ("2.svg", "Visa"), ("3.svg", "American Express"),
            ("4.svg", "Discover"), ("5.svg", "Cash"), ("check.svg", "Check")]  # same six icons as the live footer

def footer():
    svc = "".join(f'<li><a href="{s["url"]}">{e(s["name"])}</a></li>' for s in SERVICES)
    areas = "".join(f'<li><a href="{u}">{e(n)}</a></li>' for n, u in AREA_URLS)
    days = "".join(f"<li><span>{d}</span><span>Open 24 Hours</span></li>" for d in
                   ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
    pays = "".join(f'<li><img src="/assets/img/pay/{f}" alt="{a}" width="96" height="60" loading="lazy"></li>' for f, a in PAYMENTS)
    return f"""<section class="payments-band" aria-labelledby="pay-h"><div class="wrap">
<h2 id="pay-h">Accepted Payments</h2><ul class="payments">{pays}</ul>
</div></section>
<footer class="site-footer"><div class="wrap">
<div class="foot-brand">
<img src="/assets/img/logo.svg" alt="" width="150" height="150" loading="lazy">
<p>{BIZ['license']}</p>
<p>Business Number: <a href="tel:{BIZ['tel']}">{BIZ['phone']}</a><br>{email_link()}</p>
<p>{e(BIZ['street'])}, {BIZ['city']} {BIZ['region']} {BIZ['zip']}</p>
{social_icons()}
<a class="btn btn-sky" href="#schedule">Schedule A Service</a>
</div>
<div><h2>Our Services</h2><ul>{svc}</ul></div>
<div><h2>Quick Links</h2><ul>
<li><a href="/">Home</a></li><li><a href="/services">Services</a></li><li><a href="/about">About</a></li>
<li><a href="/team">Team</a></li><li><a href="/partners">Partners</a></li><li><a href="/blog">Blog</a></li>
<li><a href="/faqs">FAQs</a></li><li><a href="/financing">Financing</a></li><li><a href="/contact">Contact</a></li></ul>
<h2 style="margin-top:22px">Service Areas</h2><ul>{areas}</ul></div>
<div><h2>Business Hours</h2><ul class="hours">{days}</ul>
<p class="emergency">{icon("clock")}24/7 Emergency Plumbing Available</p></div>
<div class="legal"><span>© 2026 All Rights Reserved | {e(BIZ['name'])}</span>
<span><a href="/privacy">Privacy</a> <a href="/disclaimer">Disclaimer</a> <a href="/terms-of-use">Terms of Use</a> <a href="/web-accessibility-statement">Web Accessibility Statement</a></span></div>
</div></footer>
<div class="callbar">{call_btn("Call Now")}<a class="btn btn-primary" href="#schedule">Schedule</a></div>
<script src="/assets/js/site.js" defer></script>
</body></html>
"""

# ---------------------------------------------------------------- shared sections
def trust_strip():
    """Floating single-row trust bar; each item links somewhere useful."""
    items = [("Clear, Upfront Pricing", "/financing#coupons"),
             (f"{BIZ['reviews']} 5-Star Google Reviews", BIZ["google_reviews_url"]),
             ("Advanced Hydrojetting", "/services/drains/hydro-jetting"),
             ("Flexible Financing Options", "/financing#financing"),
             ("State-Certified Backflow Testing", "/services/backflow-testing"),
             ("24/7 Emergency Service", f"tel:{BIZ['tel']}")]
    ext = ' rel="noopener" target="_blank"'
    lis = "".join(
        f'<li><a href="{u}"{ext if u.startswith("http") else ""}>'
        f'<span class="tb-ico">{icon(icon_for(t))}</span><span>{e(t)}</span></a></li>' for t, u in items)
    return f'<div class="trust"><div class="wrap"><ul class="trust-bar">{lis}</ul></div></div>'

def review_card(r):
    name, src, text, av = r
    initial = e(name[0].upper())
    img = (f'<img src="{REVIEW_DATA["avatar_base"]}{av}=s96-c" alt="" width="48" height="48" loading="lazy" '
           f'referrerpolicy="no-referrer" onerror="this.remove()">' if av else "")
    return (f'<figure class="rv"><div class="rv-top"><span class="rv-av" aria-hidden="true">{initial}{img}</span>'
            f'<figcaption><strong>{e(name)}</strong><span class="rv-src rv-{src}">{REVIEW_SRC[src]} review</span></figcaption></div>'
            f'<div class="stars" aria-label="5 out of 5 stars">★★★★★</div><blockquote>{e(text)}</blockquote></figure>')

def reviews_strip(heading="Northeast Ohio’s Most Trusted Plumbing Team", points=None, answer=None, dark=False):
    """points: optional list of (icon, title, html_text) trust signals shown above the carousel."""
    revs = REVIEW_DATA["reviews"]
    rows = [revs[0::2], revs[1::2]]
    tracks = "".join(f'<div class="rv-row" data-dir="{d}"><div class="rv-track">{"".join(review_card(r) for r in row)}</div></div>'
                     for d, row in zip(("left", "right"), rows))
    o = REVIEW_DATA["overall"]
    return f"""<section class="block reviews{' dark' if dark else ''}" aria-labelledby="reviews-h"><div class="wrap">
<div class="section-head center"><span class="eyebrow">Reviews</span>
<h2 id="reviews-h">{e(heading)}</h2>
{f'<p class="aeo-answer">{answer}</p>' if answer else ''}
<p>Overall rating {o['rating']} from {o['count']} reviews. Here’s what neighbors are saying.</p>{review_sources(o)}</div>
{trust_points_html(points) if points else ''}</div>
<div class="rv-marquee" aria-label="Customer reviews">{tracks}</div>
<div class="wrap"><p class="center"><a class="btn btn-primary" href="{BIZ['google_reviews_url']}" rel="noopener" target="_blank">Read all reviews on Google</a></p></div>
<div class="reviews-waves" aria-hidden="true"></div></section>"""

def trust_points_html(points):
    return '<ul class="trust-points">' + "".join(
        f'<li>{icon(ic, "ico ico-lg")}<div><h3>{e(t)}</h3><p>{d}</p></div></li>' for ic, t, d in points) + "</ul>"

def ocean_art(label):
    """Decorative porthole graphic: layered animated waves, lighthouse and buoy (pure SVG, brand colours)."""
    return f"""<svg class="ocean-art" viewBox="0 0 400 400" role="img" aria-label="Illustration of ocean waves and a lighthouse seen through a ship porthole">
<defs><clipPath id="ph"><circle cx="200" cy="200" r="150"/></clipPath>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d6eaf8"/><stop offset="1" stop-color="#b1e9e8"/></linearGradient></defs>
<g clip-path="url(#ph)"><rect x="40" y="40" width="320" height="320" fill="url(#sky)"/>
<circle cx="285" cy="120" r="26" fill="#f4b730" opacity=".9"/>
<g class="oa-house"><path d="M118 230 L126 140 H146 L154 230Z" fill="#fff" stroke="#060f4a" stroke-width="4"/>
<path d="M122 186 H150 M120 208 H152" stroke="#0765b3" stroke-width="9"/><rect x="124" y="118" width="24" height="22" fill="#f4b730" stroke="#060f4a" stroke-width="4"/>
<path d="M118 118 L136 100 L154 118Z" fill="#060f4a"/><path class="oa-beam" d="M148 128 L250 100 L250 150Z" fill="#f4b730" opacity=".35"/></g>
<g class="oa-w oa-w1"><path d="M-40 236 C0 216 40 216 80 236 S160 256 200 236 280 216 320 236 400 256 440 236 520 216 560 236 V400 H-40Z" fill="#1687bf" opacity=".7"/></g>
<g class="oa-buoy"><rect x="250" y="226" width="22" height="30" rx="5" fill="#fff" stroke="#060f4a" stroke-width="4"/><rect x="250" y="236" width="22" height="9" fill="#e5484d"/><path d="M261 226 V210" stroke="#060f4a" stroke-width="4"/></g>
<g class="oa-w oa-w2"><path d="M-60 262 C-20 244 20 244 60 262 S140 280 180 262 260 244 300 262 380 280 420 262 500 244 540 262 V400 H-60Z" fill="#0765b3"/></g>
<g class="oa-w oa-w3"><path d="M-40 296 C0 280 40 280 80 296 S160 312 200 296 280 280 320 296 400 312 440 296 520 280 560 296 V400 H-40Z" fill="#022e6f"/></g></g>
<circle cx="200" cy="200" r="160" fill="none" stroke="#060f4a" stroke-width="22"/><circle cx="200" cy="200" r="150" fill="none" stroke="#b1e9e8" stroke-width="4"/>
{"".join(f'<circle cx="{200 + 160 * __import__("math").cos(k * 0.7854):.1f}" cy="{200 + 160 * __import__("math").sin(k * 0.7854):.1f}" r="6" fill="#b1e9e8"/>' for k in range(8))}
<text x="200" y="385" text-anchor="middle" font-family="Alegreya, Georgia, serif" font-weight="800" font-size="22" fill="#060f4a">{e(label)}</text></svg>"""

def gallery_strip(heading="Oceanus On the Job", lead="Real crews, real vans, real Northeast Ohio job sites. No stock photos.", share=True, dark=False):
    subj = "Photos from my Oceanus job"
    share_html = (f'<div class="share-cta"><div><h3>Have pictures or videos to share?</h3>'
                  f'<p>Leave them with a review on our Google page, or send them straight to us. We love seeing the crew’s work from your side.</p></div>'
                  f'<div class="share-acts"><a class="btn btn-primary" href="{BIZ["google_reviews_url"]}" rel="noopener" target="_blank">{icon("star", "ico")} Post on Google</a>'
                  f'<a class="btn btn-outline" href="mailto:{BIZ["email"]}?subject={subj.replace(" ", "%20")}">{icon("mail", "ico")} Send Them to Us</a></div></div>')
    figs = "".join(f'<figure class="g-item g-{i}"><img src="/assets/img/media/{f}" alt="{e(a)}" loading="lazy"></figure>'
                   for i, (f, a) in enumerate(GALLERY[:8]))
    return f"""<section class="block gallery-band{' dark' if dark else ''}" aria-labelledby="gal-h"><div class="wrap">
<div class="section-head center"><span class="eyebrow">Our work</span><h2 id="gal-h">{e(heading)}</h2><p>{e(lead)}</p></div>
<div class="gallery">{figs}</div>{share_html if share else ""}</div></section>"""

# Town centre coordinates for the service-area map pins.
CITY_COORDS = {"Medina": (41.1384, -81.8637), "Brunswick": (41.2381, -81.8418), "Wadsworth": (41.0256, -81.7299),
               "Strongsville": (41.3145, -81.8357), "Hinckley": (41.2420, -81.7454)}

def areas_block(service_label=None, current=None, heading="Serving Medina County & Northeast Ohio"):
    what = f"{service_label.lower()} " if service_label else "plumbing and drain service "
    cur_attr = ' aria-current="page"'
    links = "".join(f'<li><a href="{u}" data-city="{e(n)}"{cur_attr if n == current else ""}>{icon("pin")}{e(n)}, OH</a></li>' for n, u in AREA_URLS)
    pins = json.dumps([{"name": n, "url": u, "lat": CITY_COORDS[n][0], "lng": CITY_COORDS[n][1]} for n, u in AREA_URLS])
    return f"""<section class="block alt areas" aria-labelledby="areas-h"><div class="wrap areas-wrap">
<div><span class="eyebrow">Service areas</span><h2 id="areas-h">{e(heading)}</h2>
<p>Our locally owned team provides {e(what)}across Medina and the surrounding communities. Pick your town on the map or below.</p>
<ul class="area-links">{links}<li><a href="/service-areas">{icon("home")}All service areas</a></li></ul></div>
<div class="area-map" data-pins='{e(pins)}' data-current="{e(current or '')}" data-tel="{BIZ['tel']}" data-phone="{BIZ['phone']}" role="region" aria-label="Map of the towns Oceanus Plumbing &amp; Drain serves"><p class="map-fallback">Map loading…</p></div>
</div></section>"""

def faq_id(q):
    return "faq-" + re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")[:60].rstrip("-")

def faq_block(faqs, heading="Frequently Asked Questions", more=None):
    """more: optional list (same order as faqs) of (label, href) jump buttons shown under each answer."""
    more = more or [None] * len(faqs)
    items = "".join(
        f'<details id="{faq_id(q)}"><summary>{e(q)}</summary><div class="answer"><p>{e(a)}</p>'
        + (f'<a class="faq-more" href="{m[1]}">{e(m[0])} <span aria-hidden="true">→</span></a>' if m else "")
        + '</div></details>' for (q, a), m in zip(faqs, more))
    return f"""<section class="block faqs-sec" id="faqs" aria-labelledby="faq-h"><div class="wrap faq" style="max-width:900px">
<h2 id="faq-h" class="center">{e(heading)}</h2>{items}</div></section>"""

def schedule_section(title="Clear Pipes. Total Peace of Mind.", lead=None, preselect=None):
    title_html = "".join(f'<span class="line">{e(t)}</span>' for t in re.split(r"(?<=\.)\s+", title.strip()))
    lead = lead or "Call our local team any time — day or night — or send a request and we’ll get back to you as soon as possible."
    opts = "".join(f'<option{" selected" if o == preselect else ""}>{e(o)}</option>' for o in FORM_SERVICES)
    return f"""<section class="block cta" id="schedule" aria-labelledby="schedule-h"><div class="wrap split">
<div class="cta-copy">
<h2 id="schedule-h">{title_html}</h2>
<p class="lead">{e(lead)}</p>
<ul class="cta-points">
<li>{icon('clock', 'ico')}<span><strong>Open 24/7</strong>Day or night, every day of the week</span></li>
<li>{icon('star', 'ico')}<span><strong>Rated {REVIEW_DATA['overall']['rating']} out of 5</strong>From {REVIEW_DATA['overall']['count']} reviews</span></li>
<li>{icon('dollar', 'ico')}<span><strong>Upfront pricing</strong>Approve the cost before work begins</span></li>
<li>{icon('pin', 'ico')}<span><strong>Locally owned</strong>Based in Medina, OH</span></li>
</ul>
<div class="cta-foot"><div class="hero-actions cta-btns">{call_btn()}<a class="btn btn-outline btn-email" href="mailto:{BIZ['email']}">{icon('mail', 'ico')} Email Us</a></div>
<p>Ask about our current <a href="/financing">coupons and flexible financing</a> when you call.</p></div>
</div>
<form class="form-card schedule-form" name="schedule-service" method="post" action="/thank-you" enctype="multipart/form-data" data-netlify="true" netlify-honeypot="company">
<h3>Schedule Service</h3>
<input type="hidden" name="form-name" value="schedule-service">
<p class="hp"><label>Leave blank <input name="company" tabindex="-1" autocomplete="off"></label></p>
<div class="form-grid">
<div><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div>
<div><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
<div><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" required></div>
<div><label for="f-zip">Zip Code</label><input id="f-zip" name="zip" inputmode="numeric" pattern="[0-9]{{5}}" autocomplete="postal-code" required></div>
<div class="full"><label for="f-service">Service</label><select id="f-service" name="service" required><option value="">Select a Service</option>{opts}</select></div>
<div class="full"><label for="f-details">Provide Any Other Details</label><textarea id="f-details" name="details"></textarea></div>
<div class="full"><label for="f-photo">Upload Any Necessary Pictures</label><input id="f-photo" name="photo" type="file" accept="image/*" multiple></div>
<div class="full"><button class="btn btn-submit" type="submit">Schedule Now</button></div>
</div>
<p class="form-note">For emergencies, please call <a href="tel:{BIZ['tel']}">{BIZ['phone']}</a>.</p>
</form>
</div></section>"""

def btn_partner():
    return f"""<section class="partner-band"><div class="wrap partner">
<div><h2>Oceanus Partners with BTN</h2>
<p>When an unexpected pipe burst or severe water emergency strikes, you need more than a quick fix — you need your home back. We handle the plumbing emergency to stop the leak, and Lance and the team at <a href="{BIZ['btn']}" rel="noopener" target="_blank">Back to Normal (BTN) Restoration</a> take over the water damage and insurance claims.</p>
<p style="margin:0"><a class="btn btn-aqua" href="/partners">Our Partners</a></p></div>
<img src="/assets/img/btn-logo-white.svg" alt="Back to Normal Restoration logo" loading="lazy" width="420" height="220">
</div></section>"""

def hero_postprocess(path, html_str):
    """Move the breadcrumb trail into the page hero and give interior heroes a live-style photo header."""
    import re
    m = re.search(r'<nav class="crumbs".*?</nav>', html_str, re.S)
    hero_open = '<section class="hero hero-sm"><div class="wrap"><div>'
    if not m or hero_open not in html_str:
        return html_str
    nav_html = m.group(0).replace('<div class="wrap">', "").replace("</ol></div></nav>", "</ol></nav>")
    html_str = html_str.replace(m.group(0), "", 1)
    img = next((f for pre, f in sorted(HERO_IMG, key=lambda x: -len(x[0])) if path == pre or path.startswith(pre + "/")), "p2150993.jpg")
    nav_html = nav_html.replace('class="crumbs"', 'class="crumbs crumbs-hero"')
    new_open = (f'<section class="hero hero-sm hero-photo" style="--hero-img:url(/assets/img/media/{img})">'
                f'<div class="wrap"><div>{nav_html}')
    html_str = html_str.replace(hero_open, new_open, 1)
    # No eyebrow line between the breadcrumbs and the H1.
    return re.sub(r'(class="crumbs crumbs-hero".*?</nav>)\s*<span class="eyebrow">.*?</span>', r"\1", html_str, count=1, flags=re.S)

# ---------------------------------------------------------------- FAQ cross-linking
# First matching phrase per target wins; most specific phrases first. Max 2 links per answer
# (plus the phone number), never a link back to the page the FAQ is on.
FAQ_LINKS = [
    (r"(?:flexible |affordable )?financing(?: plans?| options?)?|payment plans?|monthly payments?|Wisetack", "/financing#financing"),
    (r"(?:seasonal |current )?coupons?|seasonal discounts?", "/financing#coupons"),
    (r"Back to Normal(?: \(BTN\))?(?: Restoration)?|BTN Restoration|restoration partners?", "/partners#btn-restoration"),
    (r"hydro-?jetting", "/services/drains/hydro-jetting"),
    (r"drain cleaning", "/services/drains/drain-cleaning"),
    (r"backflow (?:testing|prevention|preventers?|certification)", "/services/backflow-testing"),
    (r"sewer (?:line )?excavation|excavat(?:e|ion)", "/services/sewer/sewer-excavation"),
    (r"sewer line (?:installation|replacement)|new sewer lines?", "/services/sewer/sewer-line-installation"),
    (r"sewer (?:line )?repairs?", "/services/sewer/sewer-line-repair"),
    (r"(?:sewer )?camera inspections?", "/services/sewer"),
    (r"tankless(?: water heaters?)?", "/services/water-heaters/tankless-water-heaters"),
    (r"water heater repairs?", "/services/water-heaters/water-heater-repair"),
    (r"water heater (?:replacement|installation)s?|new water heaters?", "/services/water-heaters/water-heater-replacement"),
    (r"water heaters?", "/services/water-heaters"),
    (r"sump pump repairs?", "/services/sump-pumps/sump-pump-repair"),
    (r"sump pump installations?|battery backups?(?: systems?)?|new sump pumps?", "/services/sump-pumps/sump-pump-installation"),
    (r"sump pumps?", "/services/sump-pumps"),
    (r"leak detection|hidden leaks?|slab leaks?", "/services/leak-detection-repair"),
    (r"(?:main |service )?water lines?|supply lines?", "/services/water-line-repair"),
    (r"garbage disposals?", "/services/garbage-disposal-repair"),
    (r"faucets?", "/services/faucet-repair"),
    (r"toilets?", "/services/toilet-repair"),
    (r"emergency (?:plumbing|service|plumber)s?|24/7 emergency", "/services/emergency-plumbing"),
    (r"commercial (?:plumbing|facilities|clients|properties)", "/services/commercial-plumbing"),
    (r"Brunswick", "/service-areas/brunswick"), (r"Wadsworth", "/service-areas/wadsworth"),
    (r"Strongsville", "/service-areas/strongsville"), (r"Hinckley", "/service-areas/hinckley"),
    (r"service areas?", "/service-areas"),
]
_FAQ_RX = [(re.compile(r"(?<![\w-])(" + pat + r")(?![\w-])", re.I), url) for pat, url in FAQ_LINKS]
_PHONE_RX = re.compile(re.escape(BIZ["phone"]))

def link_answer(text, page):
    store, used = [], set()
    def keep(h):
        store.append(h); return f"\x00{len(store) - 1}\x00"
    text = _PHONE_RX.sub(lambda m: keep(f'<a href="tel:{BIZ["tel"]}">{m.group(0)}</a>'), text)
    for rx, url in _FAQ_RX:
        if len(used) >= 2:
            break
        base = url.split("#")[0]
        if base == page or base in used:
            continue
        for m in rx.finditer(text):
            if "\x00" in text[max(0, m.start() - 4):m.end() + 4]:
                continue
            text = text[:m.start()] + keep(f'<a href="{url}">{m.group(0)}</a>') + text[m.end():]
            used.add(base)
            break
    return re.sub("\x00(\\d+)\x00", lambda m: store[int(m.group(1))], text)

def crosslink_faqs(path, html_str):
    return re.sub(r'(<div class="answer"><p>)(.*?)(</p>)',
                  lambda m: m.group(1) + link_answer(m.group(2), path) + m.group(3), html_str, flags=re.S)

def write_page(path, html_str, priority="0.7", sitemap=True):
    target = OUT / (path.strip("/")) / "index.html" if path != "/" else OUT / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    html_str = hero_postprocess(path, html_str)
    html_str = crosslink_faqs(path, html_str)
    FAQ_COUNTS[path] = html_str.count('<details id="faq-')
    target.write_text(html_str, encoding="utf-8")
    if sitemap:
        PAGES.append((path, priority))

# ---------------------------------------------------------------- service page template
def service_page(p):
    """p: dict with keys path, name, h1, title, desc, lead, trail, included, signs, steps, faqs,
    and optional hub_links (list of (name,url,blurb)), back_to_hub (name,url), extra_html."""
    ld = [ld_business(), ld_service(p["name"], p["path"], p["desc"]), ld_faq(p["faqs"]), ld_breadcrumbs(p["trail"])]
    out = [head(p["title"], p["desc"], p["path"], ld=ld), nav(p["path"]), crumbs(p["trail"])]
    hub_note = ""
    if p.get("back_to_hub"):
        n, u = p["back_to_hub"]
        hub_note = f'<p style="margin-top:6px"><a href="{u}" style="color:var(--aqua);font-weight:700">← All {e(n.lower())}</a></p>'
    out.append(f"""<main id="main">
<section class="hero hero-sm"><div class="wrap"><div>
<span class="eyebrow">{e(p.get('eyebrow', 'Oceanus Plumbing & Drain · Medina, OH'))}</span>
<h1>{e(p['h1'])}</h1>
<p class="lead">{e(p['lead'])}</p>
<div class="hero-actions">{call_btn()}<a class="btn btn-ghost" href="#schedule">Schedule A Service</a></div>
<a class="rating" href="{BIZ['google_reviews_url']}" rel="noopener" target="_blank"><span class="stars">★★★★★</span><span class="rating-txt">{BIZ['rating']} stars · {BIZ['reviews']} Google reviews</span></a>
{hub_note}
</div></div></section>
{trust_strip()}""")
    if p.get("todo"):
        out.append(f'<div class="wrap"><p class="todo"><strong>TODO (owner):</strong> {e(p["todo"])}</p></div>')
    if p.get("hub_links"):
        cards = "".join(svc_card(n, u, b) for n, u, b in p["hub_links"])
        out.append(f"""<section class="block" aria-labelledby="hub-h"><div class="wrap">
<div class="section-head"><h2 id="hub-h">{e(p.get('hub_heading', 'Our ' + p['name'] + ' Services'))}</h2></div>
<div class="grid svc-grid">{cards}</div></div></section>""")
    inc = "".join(f"<li><strong>{e(t)}</strong> {e(d)}</li>" for t, d in p["included"])
    sig = "".join(f"<li>{e(s)}</li>" for s in p["signs"])
    out.append(f"""<section class="block {'alt' if p.get('hub_links') else ''}"><div class="wrap split">
<div><h2>What’s Included</h2><p>{e(p.get('included_intro', ''))}</p><ul class="checklist">{inc}</ul></div>
<div><h2>{e(p.get('signs_heading', 'Signs You Need It'))}</h2><p>{e(p.get('signs_intro', ''))}</p><ul class="checklist warnlist">{sig}</ul>
<p style="margin-top:18px">{call_btn('Call ' + BIZ['phone'] + ' now', cls='btn btn-primary')}</p></div>
</div></section>""")
    out.append(f"""<section class="block process dark"><div class="wrap">
<div class="section-head center"><span class="eyebrow">Our process</span><h2>How the Job Works</h2></div>
{steps_html(p["steps"])}</div></section>""")
    out.append(p.get("extra_html", ""))
    out.append(gallery_strip())
    out.append(faq_block(p["faqs"]))
    out.append(reviews_strip())
    out.append(areas_block(p["name"]))
    out.append(schedule_section(title=p.get("cta_title", "Clear Pipes. Total Peace of Mind."), preselect=p.get("preselect")))
    out.append("</main>")
    out.append(footer())
    write_page(p["path"], "\n".join(out), p.get("priority", "0.8"))

# ================================================================= PAGES
def build_home():
    path = "/"
    faqs = [
        ("Are you a licensed plumber serving Medina and Northeast Ohio?",
         f"Yes. Oceanus Plumbing & Drain is a fully licensed and state-certified plumbing company ({BIZ['license']}) proudly serving Medina and the greater Northeast Ohio area. Backed by {BIZ['reviews']} Google reviews and a {BIZ['rating']}-star rating, our local team delivers reliable, professional plumbing for residential and commercial properties."),
        ("What is hydrojetting, and is it better than traditional drain cleaning?",
         "Hydrojetting uses high-pressure water to scour the inside of your plumbing system. While a traditional drain snake only pokes a hole through a blockage, hydrojetting clears severe clogs, heavy grease buildup and invasive tree roots, restoring pipes to a like-new condition. It is our top recommendation for long-term sewer and drain health."),
        ("How do I know if my home needs professional sewer repair?",
         "Slow drains across multiple fixtures, gurgling toilets, foul sewage odors, or unusually lush green patches in your yard can all point to a sewer line problem. We use camera inspections to pinpoint the exact location of the damage before recommending a repair."),
        ("Do you repair and replace water heaters?",
         "Yes. Whether you have no hot water, a leaking tank, or want to upgrade to a high-efficiency system, our team handles both traditional tank and tankless water heater repairs and replacements."),
        ("Does my business or home need backflow testing?",
         "In Ohio, commercial facilities and residential properties with irrigation systems are required to undergo annual backflow testing. Oceanus is state-certified for backflow testing and prevention, keeping your property compliant and your drinking water safe."),
        ("Do you handle severe plumbing emergencies and water damage insurance claims?",
         "Standard plumbing maintenance is rarely covered by insurance, but sudden emergencies like a burst pipe often are. We fix the plumbing immediately, and our partner Back to Normal (BTN) Restoration handles the insurance claim and restores your property."),
    ]
    # "Plumber in Medina, OH" is owned by /service-areas/medina; the homepage targets the county + brand.
    title = "Medina County Plumber | Oceanus Plumbing & Drain"
    desc = "Medina County plumber rated 4.9 stars on 200+ Google reviews. Sump pumps, water heaters, sewer repair, hydrojetting & backflow testing. 24/7: 440-841-0021."
    ld = [ld_business(), ld_faq(faqs), ld_breadcrumbs([("Home", "/")]),
          {"@context": "https://schema.org", "@type": "WebSite", "name": BIZ["name"], "url": DOMAIN + "/"}]
    # Same six service cards (and real job photos) as the live homepage.
    featured = [
        ("Hydro-Jetting & Drain Cleaning", "/services/drains", "High-pressure water that scours away grease, roots and buildup, not just the clog."),
        ("Water Heater Install/Repair", "/services/water-heaters", "Tank and tankless water heater repair, replacement and high-efficiency upgrades."),
        ("Sewer Excavation & Repair", "/services/sewer", "Camera inspections to pinpoint the problem, then lasting sewer line repairs."),
        ("Garbage Disposal Repair & Installation", "/services/garbage-disposal-repair", "Jammed, leaking or humming garbage disposals repaired or replaced."),
        ("Water Line Repair", "/services/water-line-repair", "Leaks, low pressure and damaged supply lines found and fixed for homes and businesses."),
        ("Commercial Plumbing", "/services/commercial-plumbing", "Plumbing and compliance services that keep Medina businesses and facilities running."),
    ]
    svc_cards = "".join(svc_card(n, u, b) for n, u, b in featured)
    more = " · ".join(f'<a href="{u}">{e(n)}</a>' for n, u in [("Sump Pumps", "/services/sump-pumps"), ("Backflow Testing", "/services/backflow-testing"),
                      ("Emergency Plumbing", "/services/emergency-plumbing"), ("Leak Detection", "/services/leak-detection-repair"),
                      ("Faucets", "/services/faucet-repair"), ("Toilets", "/services/toilet-repair")])
    # Live "Why Northeast Ohio Trusts Oceanus" list (left) beside the tentacle illustration (right).
    trusts = [
        ("Clear, Upfront Pricing", "Know exactly what you’ll pay before we start. No hidden fees, ever."),
        (f"{BIZ['reviews']} 5-Star Google Reviews", f"Rated {BIZ['rating']} stars by homeowners and businesses across Medina County."),
        ("Advanced Hydrojetting", "We don’t just poke holes in clogs; we wash them away. Our high-pressure hydrojetting restores your sewer lines to pristine condition."),
        ("Flexible Financing Options", "Major plumbing repairs shouldn’t drain your savings. We offer flexible financing plans to fit your household budget."),
        ("State-Certified Backflow Testing", "Keeping your drinking water safe. We provide certified annual testing and prevention services for commercial facilities and residential irrigation."),
    ]
    trust_html = "".join(f'<li>{icon(icon_for(t), "ico ico-navy")}<div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>' for t, d in trusts)
    why = [
        ("Upfront Pricing & Savings", "Know the exact cost before we start, with zero hidden surprises — plus rotating seasonal discounts on qualifying services."),
        (f"{BIZ['reviews']} 5-Star Customer Reviews", "Our local reputation speaks for itself. We are dedicated to doing the job right the first time."),
        ("Masters of High-Level Solutions", "From precision hydrojetting and complex sewer line repairs to high-efficiency water heater installations, we deliver lasting fixes."),
        ("Flexible Financing Options", "Essential plumbing work shouldn’t have to wait. Flexible financing plans make critical repairs and upgrades affordable."),
        ("Certified Backflow Prevention", "Fully state-certified in backflow testing and prevention for commercial facilities and residential irrigation systems."),
        ("Seamless Restoration Partnerships", "Unexpected pipe burst? We partner with Lance and the experts at Back to Normal (BTN) for water damage restoration and insurance claims."),
    ]
    body = f"""<main id="main">
<section class="hero hero-home">
<video class="hero-video" muted loop playsinline preload="none" poster="/assets/img/brand/hero-poster.jpg" data-src="/assets/video/hero.mp4" aria-hidden="true"></video>
<div class="wrap">
<a class="rating" href="{BIZ['google_reviews_url']}" rel="noopener" target="_blank"><span class="stars">★★★★★</span><span class="rating-txt">{BIZ['rating']} Stars on {BIZ['reviews']} Google Reviews</span></a>
<p class="hero-kicker">5-Star Affordable Plumbing in Northeast Ohio</p>
<h1>Trusted Plumbers for Homes &amp; Businesses Across Medina County</h1>
<div class="hero-actions"><a class="btn btn-primary" href="#schedule">Schedule A Service</a>{call_btn(BIZ['phone'], cls='btn btn-ghost')}</div>
</div></section>
<section class="block trusts" aria-labelledby="trust-h"><div class="wrap">
<div><h2 id="trust-h">Why Northeast Ohio Trusts <span class="hl">Oceanus</span> for Plumbing</h2>
<p>Named after the Titan of the sea, our locally owned team brings power and precision to every job across Medina County.</p>
<ul class="trust-list">{trust_html}</ul></div>
<div class="tentacle" aria-hidden="true"><img class="t-arms" src="/assets/img/brand/tentacle.png" alt="" loading="lazy" width="1176" height="2036"><img class="t-pipe" src="/assets/img/brand/tentacle.png" alt="" loading="lazy" width="1176" height="2036"></div>
</div></section>
<div class="wave-break" aria-hidden="true"></div>
<section class="block services-band" aria-labelledby="svc-h"><div class="wrap">
<div class="section-head center"><span class="eyebrow">Services we offer</span><h2 id="svc-h">Plumbing &amp; Drain Solutions for Medina &amp; Northeast Ohio</h2>
<p>When you’re facing stubborn blockages or complex system failures, you need the Titan standard of service: high-impact, precision-driven plumbing that restores your water flow safely and efficiently.</p></div>
<div class="grid grid-3 svc-grid">{svc_cards}</div>
<p class="more-svcs">Also: {more}</p>
<p class="center"><a class="btn btn-sky" href="/services">All Services</a></p>
</div></section>
<section class="block team-band" aria-labelledby="team-h"><div class="wrap">
<div class="section-head center"><span class="eyebrow">Our team</span><h2 id="team-h">The Crew Behind the Reviews</h2>
<p>Our locally owned team, led by co-owners Jim and Mike with John and Sam, brings the same standard to every job across Medina County.</p></div>
{team_cards()}
<p class="center" style="margin-top:22px"><a href="/team">Meet the team →</a></p>
</div></section>
<section class="banner" aria-label="Schedule service"><div class="wrap">
<p class="banner-text"><span>Clear Pipes.</span> <span>Total Peace of Mind.</span></p><a class="btn btn-primary" href="#schedule">Schedule A Service</a>
</div></section>
<section class="block why" aria-labelledby="why-h"><div class="wrap">
<div class="section-head center"><h2 id="why-h">Why Choose Oceanus Plumbing &amp; Drain?</h2>
<p>At <strong>Oceanus Plumbing &amp; Drain</strong>, we believe mastering water flow means more than just fixing pipes — it’s about delivering clean, reliable, stress-free solutions from the moment you call. Here’s why Medina and Northeast Ohio property owners choose us time and again.</p></div>
{cards(why)}
</div></section>
<div class="divider" aria-hidden="true"></div>
{reviews_strip(dark=True)}
<section class="block process alt" aria-labelledby="process-h"><div class="wrap">
<div class="section-head center"><span class="eyebrow">Our process</span><h2 id="process-h">What to Expect</h2>
<p>We believe plumbing should be straightforward, clean and done right the first time. Here’s how our process works when you trust the experts at <strong>Oceanus Plumbing &amp; Drain</strong>.</p></div>
{steps_html(PROCESS)}
</div></section>
{btn_partner()}
{faq_block(faqs)}
{areas_block()}
{schedule_section()}
</main>"""
    write_page(path, head(title, desc, path, ld=ld) + nav(path) + body + footer(), "1.0")

SUMP_FAQS_GENERAL = [
    ("How often should my sump pump be replaced?",
     "Most standard sump pumps have a lifespan of 7 to 10 years. We recommend routine inspections to make sure the float switch and motor are working properly before heavy storm seasons."),
    ("Why is my sump pump running constantly?",
     "This usually points to a stuck float switch, a check valve issue, or a pump that isn’t powerful enough for your home’s surrounding water table. Our team can diagnose the root cause quickly."),
    ("Do you install battery backup sump pump systems?",
     "Yes. A battery backup system helps keep your basement dry even if a severe storm knocks out power to your neighborhood."),
    ("What happens if my sump pump fails and my basement floods?",
     "Our team will repair or replace the pump to stop incoming water. Then Lance and the team at Back to Normal (BTN) Restoration can step in to handle water extraction, drying and insurance claims."),
]

def build_sump():
    hub = ("Sump Pumps", "/services/sump-pumps")
    base_trail = [("Home", "/"), ("Services", "/services"), hub]
    btn_html = btn_partner()

    # ---- Hub
    service_page({
        "path": "/services/sump-pumps", "name": "Sump Pump Services",
        "title": "Sump Pump Services in Medina, OH | Oceanus Plumbing",
        "h1": "Sump Pump Services in Medina, OH",
        "desc": "Sump pump repair, replacement and battery backups in Medina, OH. Keep your basement dry with upfront pricing from a 4.9-star local team. Call 440-841-0021.",
        "lead": "Protect your basement from seasonal flooding with dependable sump pump service. During heavy Medina storms, your sump pump is the only thing standing between a dry basement and costly water damage.",
        "trail": base_trail,
        "hub_heading": "Sump Pump Repair & Installation",
        "hub_links": [
            ("Sump Pump Repair", "/services/sump-pumps/sump-pump-repair",
             "Pump running nonstop, not turning on, or grinding? We diagnose float switches, check valves and motors and fix the root cause."),
            ("Sump Pump Installation", "/services/sump-pumps/sump-pump-installation",
             "New and replacement sump pumps, plus battery backup systems, with the pit and discharge line set up correctly."),
        ],
        "included_intro": "Our experienced team provides routine maintenance, repairs and full replacements for failing sump systems.",
        "included": [
            ("Upfront estimating:", "transparent pricing on all repairs and new units before any work begins."),
            ("Repairs:", "float switches, check valves, motors and discharge problems."),
            ("Professional installation:", "making sure your pit and discharge lines are correctly configured."),
            ("Battery backups:", "options to keep your system running during power outages."),
            ("Prompt response:", "24/7 emergency service when your basement is taking on water."),
        ],
        "signs_heading": "Don’t Wait for the Next Heavy Rain",
        "signs_intro": "Warning signs of a failing sump pump include:",
        "signs": ["Loud grinding or unusual noises", "A pump that runs constantly without emptying the pit",
                  "A pump that fails to turn on during heavy rain", "A pump that cycles on even when the pit is dry",
                  "A system that is around 7–10 years old"],
        "steps": [
            ("Call or book online", "Reach our team 24/7 at 440-841-0021 or send a service request with photos."),
            ("Inspection & diagnosis", "We check the float switch, check valve, motor, pit and discharge line to find the real cause."),
            ("Upfront price", "You get a clear quote — repair or replacement — and approve it before we start."),
            ("Repair or install", "We fix or replace the pump, then test it through a full fill-and-pump cycle."),
            ("Cleanup & follow-up", "We leave your basement clean and, if there’s water damage, hand off to BTN Restoration."),
        ],
        "faqs": SUMP_FAQS_GENERAL,
        "extra_html": btn_html,
        "preselect": "Sump Pump Repair / Installation",
        "cta_title": "Secure Your Basement Today",
    })

    # ---- Repair
    service_page({
        "path": "/services/sump-pumps/sump-pump-repair", "name": "Sump Pump Repair",
        "title": "Sump Pump Repair in Medina, OH | Oceanus Plumbing",
        "h1": "Sump Pump Repair in Medina, OH",
        "desc": "Sump pump running nonstop or not turning on? Oceanus fixes float switches, check valves and motors in Medina, OH with upfront pricing. 24/7: 440-841-0021.",
        "lead": "A sump pump that runs nonstop, won’t turn on, or grinds is a flood waiting to happen. Our Medina team finds the real cause — usually the float switch, check valve or motor — and fixes it before the next storm.",
        "trail": base_trail + [("Sump Pump Repair", "/services/sump-pumps/sump-pump-repair")],
        "back_to_hub": hub,
        "included_intro": "Every repair visit starts with a full system check, not a guess.",
        "included": [
            ("Float switch diagnosis and replacement:", "the most common reason sump pumps fail — jammed, stuck or worn-out switches."),
            ("Check valve repair:", "stops pumped water from flowing back into the pit and short-cycling the pump."),
            ("Motor and pump testing:", "we confirm whether the motor can be saved or the unit needs replacing."),
            ("Discharge line inspection:", "clogged or frozen lines can make a good pump look broken."),
            ("Upfront pricing:", "you approve the cost before we start any work."),
        ],
        "signs_heading": "Signs Your Sump Pump Needs Repair",
        "signs_intro": "Call us if you notice any of these:",
        "signs": ["The pump runs constantly, even when the pit is empty", "The pump won’t turn on when the pit is full",
                  "Loud grinding, rattling or humming noises", "Water backing up or the pit overflowing during rain",
                  "The pump cycles on and off rapidly", "Visible rust or a float that looks stuck against the pit wall"],
        "steps": [
            ("Call 24/7", "Tell us what the pump is doing. If water is rising, we treat it as an emergency."),
            ("Diagnose the root cause", "We test the float switch, check valve, motor and discharge line to pinpoint the failure."),
            ("Repair or replace — your call", "We explain your options with a clear, upfront price. If the motor is burned out, we’ll tell you replacement is the better value."),
            ("Test the fix", "We run the pump through a full cycle to make sure it turns on, empties the pit and shuts off."),
            ("Restore if needed", "If the basement flooded, BTN Restoration takes over drying and insurance claims."),
        ],
        "faqs": [
            ("How do I know if my sump pump float switch is broken?",
             "The most common signs are a pump that won’t turn on when the basin is full of water, or a pump that runs constantly even when the basin is dry. Both need professional attention to prevent basement flooding or motor burnout."),
            ("Why is my sump pump running constantly?",
             "Usually a stuck float switch, a check valve issue, or a pump that isn’t powerful enough for your home’s water table. If the switch stays stuck in the on position, the pump can run until the motor overheats and burns out."),
            ("Is it better to repair or replace my sump pump?",
             "It depends on what failed. Replacing a float switch is a minor repair compared to a burned-out motor, which usually means a full unit replacement. We give you upfront pricing on both options before any work begins."),
            ("Do you offer emergency sump pump repair?",
             "Yes. Oceanus offers 24/7 emergency plumbing service across Medina, Brunswick, Strongsville, Wadsworth and Hinckley. Call 440-841-0021 any time."),
            ("What should I do if my sump pump fails and my basement floods?",
             "Call Oceanus right away so we can repair or replace the pump and stop the water from rising. If your home has water damage, we’ll connect you with Lance and the team at Back to Normal (BTN) Restoration for drying, restoration and insurance claims."),
        ],
        "preselect": "Sump Pump Repair / Installation",
        "cta_title": "Get Your Sump Pump Working Again",
    })

    # ---- Installation
    service_page({
        "path": "/services/sump-pumps/sump-pump-installation", "name": "Sump Pump Installation",
        "title": "Sump Pump Installation in Medina, OH | Oceanus Plumbing",
        "h1": "Sump Pump Installation in Medina, OH",
        "desc": "New and replacement sump pump installation in Medina, OH, including battery backup systems. Correct pit and discharge setup, upfront pricing. Call 440-841-0021.",
        "lead": "Whether your old pump has reached the end of its life or your basement needs better protection, our team installs new and replacement sump pumps — with battery backup options — set up correctly from the pit to the discharge line.",
        "trail": base_trail + [("Sump Pump Installation", "/services/sump-pumps/sump-pump-installation")],
        "back_to_hub": hub,
        "included_intro": "A new pump only protects your basement if the whole system is set up right.",
        "included": [
            ("Replacement of failed or aging pumps:", "most standard sump pumps last 7 to 10 years."),
            ("Pump sizing:", "matched to how much water your basement takes on and your home’s water table."),
            ("Pit and discharge line setup:", "correctly configured so water leaves your home and stays out."),
            ("Check valve installation:", "prevents backflow into the pit."),
            ("Battery backup systems:", "keep pumping when a storm knocks out the power."),
            ("Upfront pricing:", "a clear quote before installation begins, with flexible financing available."),
        ],
        "signs_heading": "When It’s Time for a New Sump Pump",
        "signs_intro": "Consider installation or replacement if:",
        "signs": ["Your pump is 7–10 years old or older", "The motor has burned out after running nonstop",
                  "Your pump can’t keep up during heavy rain or snowmelt", "Your home has no backup for power outages",
                  "Your basement takes on water and has no sump pump at all"],
        "steps": [
            ("Call or book online", "Tell us about your basement, your current pump and any past water problems."),
            ("On-site assessment", "We look at the pit, the discharge route and how much water your basement handles."),
            ("Upfront quote", "You get clear options — including battery backup — and approve the price first."),
            ("Professional installation", "We install the pump, check valve and discharge connections."),
            ("Test & walkthrough", "We run a full test cycle and show you how your new system works."),
        ],
        "faqs": [
            ("How long does a sump pump last?",
             "Most standard sump pumps have a lifespan of 7 to 10 years. Routine inspections help make sure the float switch and motor are working before heavy storm seasons."),
            ("Do you install battery backup sump pump systems?",
             "Yes. A battery backup system helps keep your basement dry even if a severe storm knocks out power to your neighborhood."),
            ("Can I finance a new sump pump?",
             "Yes. We offer flexible financing through Wisetack, subject to credit approval. Ask about current coupons too — in most cases they can be combined with financing."),
            ("Why does the discharge line setup matter?",
             "A pump can only protect your basement if the water it removes leaves your home and stays away. We make sure your pit and discharge lines are correctly configured during every installation."),
        ],
        "preselect": "Sump Pump Repair / Installation",
        "cta_title": "Protect Your Basement Before the Next Storm",
        "priority": "0.8",
    })

FIN_FAQ = ("Can I finance a major plumbing project?",
           "Yes. We offer flexible financing through Wisetack, subject to credit approval, for major projects like water heater replacements, sewer repairs and hydrojetting. In most cases you can combine a seasonal coupon with financing — mention both when you call.")

def svc(path, name, h1=None, **kw):
    """Fill in the standard title/H1 pattern for a service page and render it."""
    h1 = h1 or f"{name} in Medina, OH"
    page = {"path": path, "name": name, "h1": h1, "title": f"{h1} | Oceanus Plumbing"}
    page.update(kw)
    service_page(page)

# ---------------------------------------------------------------- Water heaters
# Sources: live /services/water-heater-repair + blog "Water Heater Repair & Upgrades in Northeast Ohio" (Oct 9 2026)
def build_water_heaters():
    hub = ("Water Heater Services", "/services/water-heaters")
    trail = [("Home", "/"), ("Services", "/services"), ("Water Heaters", hub[1])]
    pre = "Water Heater Repair / Replacement"
    svc(hub[1], "Water Heater Services",
        desc="Water heater repair, replacement and tankless installation in Medina, OH. All major tank brands, gas and electric, with upfront pricing. Call 440-841-0021.",
        lead="A failing water heater disrupts your entire daily routine. Our technicians service all major brands of traditional gas and electric tank water heaters, and when replacement is the better call, we install new tank and high-efficiency tankless systems.",
        trail=trail,
        hub_heading="Water Heater Repair, Replacement & Tankless",
        hub_links=[
            ("Water Heater Repair", "/services/water-heaters/water-heater-repair", "No hot water, lukewarm showers, rumbling or a faulty element or thermostat — we diagnose and fix it."),
            ("Water Heater Replacement", "/services/water-heaters/water-heater-replacement", "Aging or leaking tank? We install a new unit and remove and dispose of the old one."),
            ("Tankless Water Heaters", "/services/water-heaters/tankless-water-heaters", "On-demand hot water, lower energy use and a wall-mounted unit that frees up floor space."),
        ],
        included_intro="Consistent warmth and reliability for your home.",
        included=[
            ("Rapid diagnostics:", "swift repairs to restore your flow of hot water."),
            ("All major brands:", "traditional gas and electric tank water heaters."),
            ("Tankless upgrades:", "highly efficient on-demand systems for endless hot water."),
            ("Safe removal:", "complete cleanup and disposal of your old tank."),
            ("Upfront pricing:", "a clear quote you approve before any work begins."),
        ],
        signs_heading="Signs Your Water Heater Needs Attention",
        signs_intro="Fast action can prevent a bigger failure. Watch out for:",
        signs=["Inconsistent or lukewarm water temperatures", "Rumbling or popping noises from sediment buildup",
               "Rust-colored water from hot taps", "Moisture or leaks around the base of the tank", "A tank more than 10 years old"],
        steps=[
            ("Call or book online", "Tell us what’s happening — no hot water, leaks or strange noises."),
            ("Diagnose", "We check the unit, its age and condition, and the gas, electric and venting connections."),
            ("Repair or replace — upfront price", "We explain your options, from a part replacement to a new tank or tankless system, and you approve the cost first."),
            ("Do the work", "Our licensed plumbers complete the repair or installation."),
            ("Test & clean up", "We confirm hot water is flowing and leave your utility room clean."),
        ],
        faqs=[
            ("Do you install and repair high-efficiency water heaters?", "Yes. Whether you need a repair on an aging traditional unit or want to upgrade to a high-efficiency tankless system, our licensed plumbers keep your hot water consistent and reliable."),
            ("Are tankless water heaters worth the investment?", "Yes. The upfront installation cost is higher, but tankless systems can last up to 20 years, provide hot water on demand, and lower energy bills by only heating water when you need it."),
            ("Why is my water heater making a popping or rumbling noise?", "This is typically caused by sediment and mineral buildup at the bottom of the tank overheating. A professional flush and repair can often resolve it before the tank degrades further."),
            ("What happens if my water heater bursts?", "A burst tank can release 50 gallons of water into your basement in minutes. Shut off the water and the power or gas to the unit, then call us. We’ll replace the unit, and Lance at Back to Normal (BTN) Restoration handles the water extraction, drying and insurance claim."),
        ],
        extra_html=btn_partner(), preselect=pre, cta_title="Enjoy Endless Hot Water Today")

    sub_trail = lambda n, u: trail + [(n, u)]
    svc("/services/water-heaters/water-heater-repair", "Water Heater Repair",
        desc="No hot water or a noisy, leaking water heater in Medina, OH? Oceanus repairs gas and electric tank heaters of all major brands. Upfront pricing. 440-841-0021.",
        lead="Lukewarm showers, no hot water, rumbling noises or a puddle by the tank? Our technicians diagnose and repair gas and electric tank water heaters of all major brands — and tell you honestly when replacement makes more sense.",
        trail=sub_trail("Water Heater Repair", "/services/water-heaters/water-heater-repair"), back_to_hub=hub,
        included_intro="Many problems on newer units can be repaired cost-effectively.",
        included=[
            ("Heating element and thermostat repair:", "common component failures on electric and gas units."),
            ("Sediment flush:", "for rumbling or popping caused by mineral buildup in the tank."),
            ("Leak diagnosis:", "finding whether the leak is a fitting, valve or the tank itself."),
            ("All major brands:", "traditional gas and electric tank water heaters."),
            ("Upfront pricing:", "you approve the repair cost before we start."),
        ],
        signs_heading="Signs You Need Water Heater Repair",
        signs_intro="Call us if you notice:",
        signs=["No hot water, or hot water that runs out quickly", "Inconsistent or lukewarm temperatures",
               "Rumbling or popping noises from the tank", "Discolored or rust-colored hot water", "Moisture around the base of the tank"],
        steps=[
            ("Call 24/7", "If the tank is leaking, shut off the water and the power or gas to the unit first."),
            ("Diagnose", "We test the elements, thermostat, valves and burner to find the failure."),
            ("Repair or replace?", "If the unit is newer, a repair is often the best value. If it’s over 10 years old or the tank is leaking, we’ll show you replacement options."),
            ("Fix & test", "We complete the repair and confirm steady hot water."),
            ("Clean up", "We leave your utility room clean and fully operational."),
        ],
        faqs=[
            ("How do I know if my water heater needs repair or replacement?", "Replacement is usually the better choice if the unit is over 10 years old, the hot water is rust-colored, there are loud rumbling noises from sediment, or there is moisture around the base of the tank. Minor component failures on newer units, like a faulty heating element or thermostat, can often be repaired cost-effectively."),
            ("Why is my water heater making a popping or rumbling noise?", "Sediment and mineral buildup at the bottom of the tank overheats. A professional flush and repair can often resolve this before the tank degrades further."),
            ("Do you repair gas and electric water heaters?", "Yes. Our technicians service all major brands of traditional gas and electric tank water heaters."),
            ("What should I do if my water heater is leaking?", "Shut off the water valve leading to the heater and switch off the power or gas supply, then call Oceanus at 440-841-0021. If the leak caused water damage, we’ll connect you with Back to Normal (BTN) Restoration."),
        ],
        preselect=pre, cta_title="Get Your Hot Water Back")

    svc("/services/water-heaters/water-heater-replacement", "Water Heater Replacement",
        desc="Water heater replacement in Medina, OH. New gas and electric tank installs, tankless conversions and old-tank disposal, with upfront pricing and financing.",
        lead="When an aging water heater starts to fail — lukewarm showers, discolored water or a leaking tank — replacement is often the smart move. We install new tank water heaters, handle tankless conversions, and haul away your old unit.",
        trail=sub_trail("Water Heater Replacement", "/services/water-heaters/water-heater-replacement"), back_to_hub=hub,
        included_intro="A clean, code-ready replacement from start to finish.",
        included=[
            ("Tank or tankless options:", "we help you weigh upfront cost, energy use, lifespan and space."),
            ("Proper sizing:", "for your household’s hot water demand and Northeast Ohio’s cold winter groundwater."),
            ("Installation:", "gas, electric and venting connections set up correctly."),
            ("Safe removal:", "complete cleanup and disposal of your old tank."),
            ("Upfront pricing and financing:", "approve the cost first, with flexible financing available."),
        ],
        signs_heading="Signs It’s Time to Replace Your Water Heater",
        signs_intro="Most traditional tanks last 8 to 12 years. Consider replacement if:",
        signs=["Your unit is more than 10 years old", "Hot water is rust-colored or discolored",
               "The tank is leaking or there is moisture at its base", "Sediment rumbling keeps coming back",
               "Hot water runs out faster than it used to"],
        steps=[
            ("Call or book online", "Tell us about your current unit and your household’s hot water needs."),
            ("Assess your utility space", "We look at demand, fuel type, venting and space to recommend tank or tankless."),
            ("Upfront quote", "You get clear options and approve the price before installation."),
            ("Install", "A like-for-like tank replacement typically takes 3 to 5 hours; a tankless conversion generally takes a full day."),
            ("Test, clean up & haul away", "We confirm hot water, clean the area and remove the old tank."),
        ],
        faqs=[
            ("How long does a water heater replacement take?", "A standard like-for-like traditional tank replacement typically takes 3 to 5 hours. Converting from a tank to a wall-mounted tankless system requires additional gas, electrical or venting adjustments and generally takes a full day."),
            ("How long do tank water heaters last?", "The average traditional tank lasts between 8 and 12 years before sediment buildup and internal corrosion make replacement necessary."),
            ("Should I replace my tank with a tankless water heater?", "It depends on your household. Tanks have a lower upfront cost and a straightforward swap; tankless units cost more upfront but provide endless hot water, lower operating costs and can last 20 years or more. We’ll help you compare."),
            ("Do you remove the old water heater?", "Yes. We handle the complete cleanup and disposal of your old tank."),
            FIN_FAQ,
        ],
        preselect=pre, cta_title="Upgrade Your Hot Water")

    svc("/services/water-heaters/tankless-water-heaters", "Tankless Water Heaters",
        h1="Tankless Water Heater Installation in Medina, OH",
        desc="Tankless water heater installation in Medina, OH. Endless on-demand hot water, lower energy bills and a 20+ year lifespan with routine care. Call 440-841-0021.",
        lead="Tankless water heaters heat water only when you turn on a hot tap — so your household doesn’t run out during peak use. We install properly sized tankless systems built for Northeast Ohio winters, including full conversions from a traditional tank.",
        trail=sub_trail("Tankless Water Heaters", "/services/water-heaters/tankless-water-heaters"), back_to_hub=hub,
        included_intro="Everything needed for a tankless system that performs in cold Ohio winters.",
        included=[
            ("Sizing for winter groundwater:", "properly sized units deliver consistent output when incoming water is coldest."),
            ("Tank-to-tankless conversions:", "including the gas, electrical and venting adjustments."),
            ("Wall-mounted installation:", "frees up floor space in your basement or utility closet."),
            ("Old tank removal:", "complete cleanup and disposal."),
            ("Upfront pricing and financing:", "a clear quote and flexible financing for the upgrade."),
        ],
        signs_heading="Is Tankless Right for You?",
        signs_intro="A tankless upgrade is worth a look if:",
        signs=["Your household runs out of hot water at peak times", "Your tank water heater is nearing the end of its life",
               "You want lower operating costs with no standby heat loss", "You need more floor space in the basement or utility room"],
        steps=[
            ("Call or book online", "Tell us about your home and how much hot water you use."),
            ("Assess demand & space", "We evaluate simultaneous hot water demand, fuel type and venting."),
            ("Upfront quote", "You get a clear price for the unit and any conversion work."),
            ("Install", "A tank-to-tankless conversion generally takes a full day."),
            ("Test & walkthrough", "We confirm steady hot water and show you how to maintain your system."),
        ],
        faqs=[
            ("Are tankless water heaters worth it in Northeast Ohio winters?", "Yes. Winter groundwater is cold here, but properly sized tankless units engineered for northern climates deliver continuous hot water efficiently. Lower operating costs, space savings and a long lifespan make them a strong long-term investment for many Medina homeowners."),
            ("How long does a tankless water heater last?", "With routine maintenance, tankless units can last 20 years or more — nearly double the lifespan of a traditional tank."),
            ("How long does a tankless installation take?", "Converting from a traditional tank to a wall-mounted tankless system requires additional gas, electrical or venting adjustments and generally takes a full day."),
            ("Will I really never run out of hot water?", "Because water is heated instantly as it flows through the unit, a properly sized tankless system won’t run out of hot water during peak usage the way a storage tank can."),
            FIN_FAQ,
        ],
        preselect="Tankless Water Heater", cta_title="Go Tankless")

# ---------------------------------------------------------------- Sewer
# Sources: live /services/sewer-repair + blog "Sewer Line Repair in Medina, OH" (Dec 8 2026)
SEWER_SIGNS = ["Slow drains across multiple fixtures at once", "Toilets that gurgle or bubble",
               "Sewer odors indoors or in the yard", "Water backing up into a floor drain or tub",
               "Unusually lush or soggy patches in the yard"]

def build_sewer():
    hub = ("Sewer Services", "/services/sewer")
    trail = [("Home", "/"), ("Services", "/services"), ("Sewer Services", hub[1])]
    sub_trail = lambda n, u: trail + [(n, u)]
    svc(hub[1], "Sewer Services", h1="Sewer Line Services in Medina, OH",
        desc="Sewer line repair, replacement and excavation in Medina, OH. Camera inspections first, then the fix your line actually needs. Upfront pricing. 440-841-0021.",
        lead="A failing sewer line threatens the safety and foundation of your property. We diagnose with a camera first, then repair, replace or excavate with precision — following local municipal sewer connection codes.",
        trail=trail, hub_heading="Sewer Repair, Installation & Excavation",
        hub_links=[
            ("Sewer Line Repair", "/services/sewer/sewer-line-repair", "Cracks, roots, sags and backups — camera-diagnosed spot repairs and trenchless options."),
            ("Sewer Line Installation", "/services/sewer/sewer-line-installation", "Full sewer line replacement with new pipe that meets current code."),
            ("Sewer Excavation", "/services/sewer/sewer-excavation", "Traditional excavation for collapsed, sagging or badly offset lines."),
        ],
        included_intro="Everything needed to find the problem and fix it for good.",
        included=[
            ("Camera diagnostics:", "pinpointing the exact failure to save your landscaping."),
            ("Hydrojetting:", "clearing grease, sludge and roots when the pipe is intact."),
            ("Spot repairs, trenchless lining and full replacement:", "matched to what the camera finds."),
            ("Precision excavation:", "following strict safety and local municipal sewer connection codes."),
            ("Upfront estimating:", "a clear explanation of your options and a fixed price before work begins."),
        ],
        signs_heading="Don’t Ignore the Signs of Sewer Failure",
        signs_intro="Sewer backups are a significant health risk. Watch for:", signs=SEWER_SIGNS,
        steps=[
            ("Call 24/7", "If sewage is backing up, stop running water and call 440-841-0021."),
            ("Camera inspection", "We run a camera through the line to see roots, cracks, sags or collapses and mark their location."),
            ("Review & upfront quote", "You see the footage and get a fixed-price recommendation: cleaning, spot repair, trenchless or replacement."),
            ("Repair", "Our crew completes the work, with excavation kept to only what’s needed."),
            ("Clean the line & restore", "We clear the full line, and BTN Restoration handles any backup cleanup and insurance claim."),
        ],
        faqs=[
            ("How do I know if my property needs a sewer repair?", "Warning signs include backups across multiple fixtures, gurgling toilets, sewage odors and unusually lush patches of grass in your yard. We use video diagnostics to find the exact cause before quoting any excavation."),
            ("Do I need sewer repair or just a drain cleaning?", "If only one drain is slow, it’s usually a local clog. If several fixtures back up at once, toilets gurgle, or you smell sewage, the main line is likely blocked or damaged. A camera inspection shows which one you’re dealing with."),
            ("Who is responsible for the sewer line?", "In most Medina County communities, the sewer lateral running from your foundation to the street is the property owner’s responsibility, while the public sanitary sewer is maintained by the county or city."),
            ("Will insurance cover a broken sewer line?", "Standard homeowners insurance rarely covers gradual pipe degradation. If a sudden collapse or backup causes damage inside your home, our partners at Back to Normal (BTN) can assess the insurance claim for the cleanup and restoration."),
            FIN_FAQ,
        ],
        extra_html=btn_partner(), preselect="Sewer Line Repair / Installation", cta_title="Restore Your Property and Peace of Mind")

    svc("/services/sewer/sewer-line-repair", "Sewer Line Repair",
        desc="Sewer line repair in Medina, OH: camera inspections, spot repairs and trenchless pipe lining for cracked, root-filled or sagging lines. Call 440-841-0021.",
        lead="Slow drains throughout the house, gurgling toilets or sewer smells point to a main line problem, not a simple clog. We find the damage on camera and repair only what your line actually needs.",
        trail=sub_trail("Sewer Line Repair", "/services/sewer/sewer-line-repair"), back_to_hub=hub,
        included_intro="The camera comes first, so you only pay for the fix your line needs.",
        included=[
            ("Sewer camera inspection:", "roots, cracks, sags, offset joints and grease show up clearly on video."),
            ("Spot repair:", "replacing just a cracked joint or short damaged section with a small excavation."),
            ("Trenchless pipe lining:", "a resin-coated liner cured inside the old pipe, with little or no digging."),
            ("Hydrojetting:", "cleaning the full line so the repair isn’t paired with buildup that causes the next backup."),
            ("Fixed upfront pricing:", "no hourly quotes — you approve the cost first."),
        ],
        signs_heading="Warning Signs of a Failing Sewer Line", signs_intro="Call us if you notice:", signs=SEWER_SIGNS,
        steps=[
            ("Access the line", "We feed a camera in through your sewer cleanout."),
            ("Find & locate the problem", "We identify the damage and mark its depth and position on the surface."),
            ("Review it with you", "You see the footage and get a fixed-price recommendation before anything else happens."),
            ("Repair", "Spot repair, trenchless lining or — if needed — replacement."),
            ("Clean & verify", "We clear the full line and confirm everything is flowing."),
        ],
        faqs=[
            ("What is trenchless sewer repair?", "A minimally invasive method where we access your sewer line from an existing cleanout and install an epoxy liner, creating a durable new pipe inside the old one without digging up your landscaping."),
            ("Is trenchless repair right for every home?", "No. Pipe lining works well when the old pipe is still mostly in shape, but a fully collapsed, badly sagging or offset line often needs traditional excavation. A camera inspection determines whether your line is a candidate."),
            ("What causes sewer line damage in Medina County?", "Most damage comes from tree roots, aging clay or cast iron pipe, and grease or flushed debris building up inside the line — often more than one at once."),
            ("What is a sewer scope?", "Another name for a sewer camera inspection, often used by home inspectors and buyers. It’s a smart step before buying an older home, since standard inspections don’t usually include it."),
            ("What should I do if sewage backs up into my home?", "Stop using water right away, keep children and pets away, take photos, and call Oceanus 24/7 at 440-841-0021. We’ll clear the line, find the cause, and bring in Back to Normal Restoration if there’s water damage."),
        ],
        preselect="Sewer Line Repair / Installation", cta_title="Schedule a Sewer Camera Inspection")

    svc("/services/sewer/sewer-line-installation", "Sewer Line Installation",
        h1="Sewer Line Installation & Replacement in Medina, OH",
        desc="Sewer line installation and full replacement in Medina, OH. New pipe to current code, municipal connections handled, upfront pricing and financing. 440-841-0021.",
        lead="When a sewer line is damaged along much of its length or the old pipe has deteriorated throughout, full replacement is often the lasting fix. We install new sewer pipe that meets current code, from your foundation to the connection at the main.",
        trail=sub_trail("Sewer Line Installation", "/services/sewer/sewer-line-installation"), back_to_hub=hub,
        included_intro="A complete, code-compliant new sewer line.",
        included=[
            ("Camera assessment first:", "confirming replacement is really needed before any digging."),
            ("Old pipe removal:", "clay, cast iron or damaged sections taken out."),
            ("New pipe installation:", "installed to current code."),
            ("Municipal connections:", "careful attention to local sewer connection codes and any required permits."),
            ("Upfront pricing and financing:", "a fixed price you approve, with flexible financing for major projects."),
        ],
        signs_heading="When You May Need a New Sewer Line",
        signs_intro="Replacement is often the right call when:",
        signs=["The camera shows damage along much of the line", "Older clay or cast iron pipe is cracking or corroding throughout",
               "You keep paying to clear the same backups", "A section has collapsed or sagged badly",
               "A renovation or addition needs a new or relocated line"],
        steps=[
            ("Camera inspection", "We confirm the condition and route of your existing line."),
            ("Plan & upfront quote", "We map the route, depth and what sits above it, and give you a fixed price."),
            ("Permits & utilities", "We handle required permits and connection requirements."),
            ("Install", "Old pipe out, new pipe in, connected to code."),
            ("Restore & verify", "We backfill, clean up and confirm full flow."),
        ],
        faqs=[
            ("How long does a sewer line replacement take?", "Trenchless repairs can often be completed in a single day, while full traditional excavations generally take 2 to 3 days depending on depth, weather and utility lines."),
            ("What affects the cost of a new sewer line?", "Mainly the length and depth of the line, the pipe material, whether a driveway, patio or mature tree is in the way, and whether permits or a new connection at the main are needed. You get a fixed-price quote after a camera inspection and site assessment."),
            ("Is the sewer line my responsibility?", "In most Medina County communities, the sewer lateral from your foundation to the street belongs to the property owner."),
            FIN_FAQ,
        ],
        preselect="Sewer Line Repair / Installation", cta_title="Get a New Sewer Line Done Right")

    svc("/services/sewer/sewer-excavation", "Sewer Excavation",
        desc="Sewer excavation in Medina, OH for collapsed, sagging or offset sewer lines. Camera-targeted digging, code-compliant repairs and upfront pricing. 440-841-0021.",
        lead="Some sewer problems can’t be fixed from inside the pipe. When a line has collapsed, sags badly or is offset, our crews specialize in traditional full-scale excavation across Medina — targeted by camera so we dig only where we need to.",
        trail=sub_trail("Sewer Excavation", "/services/sewer/sewer-excavation"), back_to_hub=hub,
        included_intro="Precision excavation that respects your property.",
        included=[
            ("Camera-targeted digging:", "we mark the exact depth and location before excavating."),
            ("Spot or full-length excavation:", "only as much as the damage requires."),
            ("Safety and code compliance:", "strict safety practices and local municipal sewer connection codes."),
            ("Pipe replacement:", "damaged sections replaced with new pipe to current code."),
            ("Transparent upfront estimating:", "a clear explanation of excavation options and a fixed price."),
        ],
        signs_heading="When Excavation Is Needed",
        signs_intro="Excavation is usually the right approach when:",
        signs=["The line has fully collapsed", "A section has a severe sag or belly", "Joints are badly offset",
               "Damage is too severe for trenchless lining", "Sewage is backing up into the home"],
        steps=[
            ("Camera & locate", "We find the failure and mark it on the surface."),
            ("Upfront quote", "You see the footage and approve a fixed price."),
            ("Excavate safely", "We dig to the damaged section, protecting utilities and as much landscaping as possible."),
            ("Repair or replace pipe", "New pipe installed and connected to code."),
            ("Backfill & verify", "We restore the trench, clean the line and confirm flow."),
        ],
        faqs=[
            ("How long does a sewer excavation take?", "Full traditional excavations generally take 2 to 3 days depending on the depth, weather and utility lines."),
            ("Can you avoid digging up my whole yard?", "Often, yes. Because the camera pinpoints the problem, spot repairs keep the excavation small. If the pipe is still mostly intact, trenchless lining may avoid digging altogether."),
            ("Why can’t hydrojetting fix a collapsed pipe?", "Hydrojetting cleans the inside of a structurally sound pipe. If the camera shows the pipe has collapsed, it needs to be excavated and replaced."),
            ("What if a sewer collapse caused a backup in my home?", "Oceanus stops the plumbing problem immediately, and our partners at Back to Normal (BTN) handle the hazardous cleanup, restoration and insurance negotiations."),
            FIN_FAQ,
        ],
        preselect="Sewer Excavation", cta_title="Get a Sewer Excavation Quote")

# ---------------------------------------------------------------- Drains
# Sources: live /services/hydrojetting-drain-cleaning + blogs "Snaking vs. Hydrojetting" and "Hydrojetting in Northeast Ohio"
def build_drains():
    hub = ("Drain Services", "/services/drains")
    trail = [("Home", "/"), ("Services", "/services"), ("Drain Services", hub[1])]
    sub_trail = lambda n, u: trail + [(n, u)]
    svc(hub[1], "Drain Services", h1="Drain Cleaning & Hydro-Jetting in Medina, OH",
        desc="Drain cleaning and hydro-jetting in Medina, OH. Clear clogs, grease and tree roots for good. Fixed upfront pricing, 24/7 emergency service. 440-841-0021.",
        lead="When a drain or sewer line blocks, it’s more than an inconvenience — it’s a hygiene emergency. Our licensed plumbers clear, repair and maintain residential and commercial drains, from a single clogged sink to a root-filled main line.",
        trail=trail, hub_heading="Drain Cleaning & Hydro-Jetting",
        hub_links=[
            ("Drain Cleaning", "/services/drains/drain-cleaning", "Fast clearing for clogged sinks, tubs, showers and floor drains."),
            ("Hydro-Jetting", "/services/drains/hydro-jetting", "High-pressure water that scours grease, scale and roots from the full pipe wall."),
        ],
        included_intro="The right method for the clog you actually have.",
        included=[
            ("Fixed upfront pricing:", "no hidden fees or hourly rate surprises."),
            ("Drain snaking:", "the right tool for single-fixture clogs like hair or food."),
            ("Hydro-jetting:", "for main lines, grease, scale, roots and recurring clogs."),
            ("Camera inspection:", "to see the problem and confirm the pipe is sound before jetting."),
            ("Same-day & 24/7 emergency service:", "we prioritize urgent blockages."),
        ],
        signs_heading="Warning Signs of a Drain Problem",
        signs_intro="Ignoring a slow drain can escalate into a plumbing disaster. Watch for:",
        signs=["Gurgling noises", "Recurring clogs that snaking can’t fix", "Foul odors", "Multiple slow drains at once"],
        steps=[
            ("Call or book online", "We prioritize urgent blockages, 24/7."),
            ("Find the clog", "We check which fixtures are affected and, for main lines, run a camera."),
            ("Upfront price", "You approve a fixed price for snaking or hydro-jetting."),
            ("Clear the line", "We clear the blockage and clean the pipe."),
            ("Verify & clean up", "We test the flow and leave your home clean."),
        ],
        faqs=[
            ("How is hydro-jetting different from traditional snaking?", "Snaking pierces a small hole through a clog to restore basic flow. Hydro-jetting uses highly pressurized water to scour the entire inner diameter of your pipes, removing grease, scale and sludge to prevent future backups."),
            ("When is snaking enough?", "For a single clogged fixture, like a tub filled with hair or a sink clogged with food, snaking is a cost-effective fix. Multi-fixture backups, gurgling toilets or repeated clogs call for hydro-jetting."),
            ("Can hydro-jetting remove tree roots?", "Yes. High-pressure hydro-jetting is very effective at cutting through and flushing invasive tree roots from your main sewer line."),
            ("What if a clog already caused a pipe burst or backup?", "We handle the plumbing repair, and our partners at Back to Normal (BTN) handle the drying, restoration and insurance claim."),
        ],
        extra_html=btn_partner(), preselect="Drain Cleaning", cta_title="Schedule Your Drain Clearing Service Today")

    svc("/services/drains/drain-cleaning", "Drain Cleaning",
        desc="Drain cleaning in Medina, OH for clogged sinks, tubs, showers and floor drains. Same-day and 24/7 emergency service with fixed upfront pricing. 440-841-0021.",
        lead="A clogged sink, tub or floor drain can stop your day cold. Our team clears the blockage fast — and if the clog keeps coming back or affects several fixtures, we’ll tell you whether it’s really a main line problem.",
        trail=sub_trail("Drain Cleaning", "/services/drains/drain-cleaning"), back_to_hub=hub,
        included_intro="Residential and commercial drain clearing done right.",
        included=[
            ("Sinks, tubs, showers and floor drains:", "clearing hair, food, soap scum and buildup."),
            ("Drain snaking:", "the cost-effective fix for single-fixture clogs."),
            ("Main line diagnosis:", "if several drains are slow, we check whether the main line is the real problem."),
            ("Fixed upfront pricing:", "no hidden fees or hourly surprises."),
            ("Same-day & 24/7 emergency service:", "for urgent blockages."),
        ],
        signs_heading="Signs You Need Drain Cleaning", signs_intro="Call us if you notice:",
        signs=["A sink, tub or shower draining slowly", "Water pooling around a floor drain", "Gurgling from drains",
               "Bad odors from a drain", "Clogs that return after DIY fixes"],
        steps=[
            ("Call or book online", "Tell us which drains are affected."),
            ("Diagnose", "One slow drain usually means a local clog; several at once point to the main line."),
            ("Upfront price", "You approve a fixed price before we start."),
            ("Clear the drain", "We remove the clog and restore full flow."),
            ("Test & clean up", "We run water through the fixture and leave the area clean."),
        ],
        faqs=[
            ("Why does my drain keep clogging?", "Snaking pokes a hole through a clog but can leave grease, scale and debris on the pipe walls, which catch new debris. If a clog keeps returning, hydro-jetting cleans the full pipe wall."),
            ("Is one slow drain a sewer problem?", "Usually not. A single slow drain typically means a local clog. When several fixtures are affected at once, the problem is almost always in the main sewer line."),
            ("Do you offer emergency drain cleaning?", "Yes. We offer same-day and 24/7 emergency service and prioritize urgent blockages. Call 440-841-0021."),
            ("Do you clean commercial drains?", "Yes. Our licensed plumbers handle the clearing, repair and long-term maintenance of residential and commercial drainage systems."),
        ],
        preselect="Drain Cleaning", cta_title="Get Your Drains Flowing Again")

    svc("/services/drains/hydro-jetting", "Hydro-Jetting",
        desc="Hydro-jetting in Medina, OH: high-pressure water scours grease, scale and tree roots from sewer and drain lines. Camera inspection first. Call 440-841-0021.",
        lead="We don’t just poke holes in clogs — we wash them away. High-pressure hydro-jetting scrubs the full inside of your pipes, clearing grease, calcified scale and invasive tree roots that keep bringing clogs back.",
        trail=sub_trail("Hydro-Jetting", "/services/drains/hydro-jetting"), back_to_hub=hub,
        included_intro="A pressure wash for the inside of your pipes.",
        included=[
            ("High-definition camera inspection first:", "to locate the blockage and confirm the pipe is structurally sound."),
            ("Pressure calibrated to your pipes:", "safe for your plumbing when performed by a licensed professional."),
            ("Multi-directional nozzle:", "forward jets break the blockage while rear jets scrub the pipe walls."),
            ("Root, grease and scale removal:", "washed safely into the municipal sewer."),
            ("Chemical-free:", "relies entirely on water."),
        ],
        signs_heading="When You Need Hydro-Jetting", signs_intro="Hydro-jetting is the right call for:",
        signs=["Repeated clogs after previous snaking", "Multi-fixture backups or slow main lines", "Gurgling toilets",
               "Tree root intrusion", "Heavy grease or scale buildup"],
        steps=[
            ("Video inspection", "We send a camera down the line to find the blockage and check the pipe’s condition."),
            ("Upfront price", "You approve a fixed price before we start."),
            ("Pressurized cleaning", "A specialized hose with a multi-directional nozzle scrubs the pipe clean."),
            ("Flush the line", "Roots, grease and sludge are washed safely into the municipal sewer."),
            ("Verify", "We confirm full flow. If the camera shows a collapsed pipe, we’ll recommend sewer repair instead."),
        ],
        faqs=[
            ("Is hydro-jetting safe for older pipes?", "Yes. Before jetting, our technicians perform a high-definition camera inspection to assess the structural integrity of your pipes and adjust the water pressure accordingly."),
            ("How is hydro-jetting different from snaking?", "Snaking pierces a small hole through a clog. Hydro-jetting scours the entire inner diameter of the pipe, removing grease, scale and sludge to prevent future backups."),
            ("Can hydro-jetting remove tree roots?", "Yes. It cuts through and flushes invasive tree roots from your main sewer line."),
            ("When won’t hydro-jetting work?", "If the camera shows the pipe has already collapsed, hydro-jetting can’t fix it. In that case we move to sewer excavation and repair to replace the damaged section."),
            FIN_FAQ,
        ],
        preselect="Hydro-Jetting", cta_title="Clear Your Lines for Good")

# ---------------------------------------------------------------- Standalone services
# Sources: live /services/{backflow-testing, water-line-repair, garbage-disposal-repair, faucet-repair,
# commercial-plumbing}, /partners FAQ, footer hours. Emergency, leak detection and toilet repair have
# NO live page: copy uses only facts stated elsewhere on the site, plus visible TODOs.
def build_standalone():
    T = lambda n, u: [("Home", "/"), ("Services", "/services"), (n, u)]

    svc("/services/emergency-plumbing", "Emergency Plumbing", h1="24/7 Emergency Plumber in Medina, OH",
        desc="24/7 emergency plumber in Medina, OH. Burst pipes, sewer backups, failed sump pumps and leaking water heaters. Call Oceanus any time: 440-841-0021.",
        lead="Plumbing problems don’t wait for business hours, so neither do we. Oceanus answers 24 hours a day, 7 days a week across Medina, Brunswick, Strongsville, Wadsworth and Hinckley.",
        trail=T("Emergency Plumbing", "/services/emergency-plumbing"),
        todo="Confirm emergency response details to publish (typical arrival time, any after-hours fee policy). Nothing about response times has been stated here because the live site doesn’t give one.",
        included_intro="We stop the water first, then fix the cause.",
        included=[
            ("Burst and leaking pipes:", "we contain the leak and repair the plumbing."),
            ("Sewer backups:", "clearing the line and finding the cause with a camera."),
            ("Failed sump pumps:", "repair or replacement to stop rising water."),
            ("Leaking or burst water heaters:", "isolating the leak and replacing the unit."),
            ("Restoration handoff:", "Lance and the team at Back to Normal (BTN) take over drying, cleanup and insurance claims."),
        ],
        signs_heading="Call Right Away If You Have",
        signs_intro="These can’t wait until morning:",
        signs=["A burst pipe or active leak", "Sewage backing up into a floor drain, tub or toilet",
               "A sump pump that has stopped while water rises", "A leaking or ruptured water heater", "No water to the house"],
        steps=[
            ("Stop the water if you can", "Shut off the main water valve — or the valve and power/gas to a leaking water heater. For a sewer backup, stop running water."),
            ("Call 440-841-0021", "Our team answers 24/7."),
            ("We secure the plumbing", "A licensed plumber contains the leak and makes the repair, with upfront pricing."),
            ("Restoration begins", "If there’s water damage, we notify BTN Restoration to start drying and the insurance claim."),
            ("Follow-up", "We make sure everything is flowing and dry."),
        ],
        faqs=[
            ("Are you really available 24/7?", "Yes. Oceanus offers 24/7 emergency plumbing service across Medina, Brunswick, Strongsville, Wadsworth and Hinckley. Call 440-841-0021 any time, day or night."),
            ("If a pipe bursts, who do I call first — the plumber or the restoration company?", "Call Oceanus first to stop the active water source. You can’t begin drying or restoring a home until the plumbing failure is resolved. We contain the leak, make the repair, and notify Back to Normal (BTN) to start the restoration."),
            ("Does insurance cover emergency plumbing?", "Routine plumbing repairs usually aren’t covered, but sudden and accidental damage like a burst pipe often is. We document the plumbing repair, and BTN Restoration works directly with your insurance adjuster on the water damage."),
            ("What should I do while I wait?", "Shut off the main water valve if you can, keep children and pets away from sewage, take photos of the damage for insurance, and don’t try to clean up sewage yourself."),
        ],
        extra_html=btn_partner(), preselect="Emergency Plumbing", cta_title="Plumbing Emergency? Call Now.", priority="0.8")

    svc("/services/leak-detection-repair", "Leak Detection & Repair",
        desc="Leak detection and repair in Medina, OH. Non-invasive diagnostics pinpoint hidden and underground leaks, then we fix them with upfront pricing. 440-841-0021.",
        lead="A hidden leak can erode your foundation, ruin landscaping and send your water bill soaring. We pinpoint the exact source with non-invasive diagnostics, then repair it with as little disruption as possible.",
        trail=T("Leak Detection & Repair", "/services/leak-detection-repair"),
        todo="Confirm which leak detection methods/equipment Oceanus uses (e.g. acoustic, thermal, pressure testing) so they can be named. The live site only says “non-invasive diagnostics.”",
        included_intro="Find it precisely, fix it properly.",
        included=[
            ("Non-invasive diagnostics:", "pinpointing the exact source of the leak quickly."),
            ("Underground water line leaks:", "with trenchless repair when ground conditions and codes allow."),
            ("Leaks under sinks and at fixtures:", "worn O-rings, cartridges, seals and supply lines."),
            ("Water heater and appliance leaks:", "finding whether it’s a fitting, valve or the tank."),
            ("Upfront pricing:", "you approve the repair before we start."),
        ],
        signs_heading="Signs of a Hidden Leak",
        signs_intro="Call us if you notice:",
        signs=["Unexplained spikes in your water bill", "Unusually low water pressure throughout the house",
               "Persistent puddles in your yard when it hasn’t rained", "Water stains, damp spots or a musty smell", "The sound of running water when nothing is on"],
        steps=[
            ("Call or book online", "Tell us what you’ve noticed — bills, pressure, puddles or stains."),
            ("Locate the leak", "Non-invasive diagnostics pinpoint the source."),
            ("Upfront quote", "You get repair options, including minimal-disruption methods when possible."),
            ("Repair", "We fix the leak with high-quality materials."),
            ("Verify & restore", "We confirm the leak is stopped. If there’s water damage, BTN Restoration takes over."),
        ],
        faqs=[
            ("What are the signs of an underground water line leak?", "Unexplained spikes in your monthly water bill, unusually low water pressure throughout your home, or persistent puddles in your yard even when it hasn’t rained."),
            ("Do you offer trenchless leak repair?", "Yes. When ground conditions and municipal codes allow, we use trenchless technology to repair underground water lines with minimal disruption to your landscaping."),
            ("Can a small drip really raise my water bill?", "Yes. A continuous drip can waste hundreds of gallons of water over a month, causing a noticeable spike in your utility bill."),
            ("What if the leak already caused water damage?", "We stop the leak and secure your plumbing, and our partners at Back to Normal (BTN) handle drying, cleanup and the insurance claim."),
        ],
        preselect="Leak Detection & Repair", cta_title="Stop Leaks Before They Sink Your Property")

    svc("/services/backflow-testing", "Backflow Testing",
        desc="State-certified backflow testing in Medina, OH for businesses and irrigation systems. Annual testing, on-site repairs and reports filed for you. 440-841-0021.",
        lead="Changes in water pressure can let contaminated water flow backward into the clean municipal supply. Ohio requires backflow prevention devices to be tested every year — and Oceanus is fully state-certified to test, repair and certify them.",
        trail=T("Backflow Testing", "/services/backflow-testing"),
        included_intro="Compliance handled from test to paperwork.",
        included=[
            ("State-certified inspectors:", "fully authorized to test and certify your device."),
            ("On-site repairs:", "our trucks carry parts to repair or rebuild most standard backflow preventers and re-test the same visit."),
            ("Paperwork filed for you:", "we submit passing test reports directly to your local water authority."),
            ("Automatic annual reminders:", "we add you to our system so you never miss a test."),
            ("Commercial service agreements:", "competitive commercial pricing for facilities and multi-family complexes."),
        ],
        signs_heading="Who Needs Backflow Testing?",
        signs_intro="Annual testing is required for:",
        signs=["Commercial facilities", "Multi-family complexes", "Homes with lawn irrigation systems",
               "Any property with a backflow prevention assembly", "Properties that received a notice from the water authority"],
        steps=[
            ("Schedule your test", "Call or book online — we keep disruption to a minimum."),
            ("Test the assembly", "A state-certified tester checks your backflow preventer."),
            ("Repair if needed", "If it fails, we repair or rebuild it on-site and re-test."),
            ("File the report", "We submit the passing results to your local water authority."),
            ("Annual reminder", "We remind you automatically when next year’s test is due."),
        ],
        faqs=[
            ("What is backflow testing, and does my property need it?", "Backflow testing makes sure contaminated water can’t flow backward into the clean municipal supply. The state requires annual testing for commercial facilities and many residential irrigation systems."),
            ("How often does backflow testing need to be done?", "The State of Ohio and local municipalities require backflow prevention assemblies to be tested and certified annually by a licensed professional."),
            ("What happens if my device fails?", "Our technicians carry the parts to repair or rebuild most standard backflow preventers immediately, so we can re-test and certify the device during the same visit."),
            ("Do I have to submit the paperwork myself?", "No. Oceanus submits the certified, passing test results directly to your local water authority on your behalf."),
            ("Can I finance commercial backflow testing?", "Yes. For commercial clients and property managers, we can structure custom payment terms to fit your facility’s budget."),
        ],
        preselect="Backflow Testing", cta_title="Schedule Your Annual Compliance Test")

    svc("/services/water-line-repair", "Water Line Repair",
        desc="Water line repair in Medina, OH. Underground main line leaks found fast with non-invasive diagnostics, trenchless repair when possible. Call 440-841-0021.",
        lead="An underground water line leak can erode your foundation, ruin landscaping and make your utility bills skyrocket. We find the leak fast and restore your main line with minimal disruption.",
        trail=T("Water Line Repair", "/services/water-line-repair"),
        included_intro="Swift diagnostics and a lasting repair.",
        included=[
            ("Non-invasive diagnostics:", "pinpointing the exact source of the leak quickly."),
            ("Multiple repair options:", "repairing lines with minimal disruption when possible."),
            ("Trenchless repair:", "when ground conditions and municipal codes allow."),
            ("High-quality materials:", "for long-term durability."),
            ("Upfront pricing:", "you approve the cost before work begins."),
        ],
        signs_heading="Signs of a Main Water Line Leak", signs_intro="Watch out for:",
        signs=["Unexplained spikes in your water bill", "Unusually low water pressure throughout the house", "Persistent puddles in your yard"],
        steps=[
            ("Call us", "Call right away if you suspect a leak."),
            ("Locate the leak", "Non-invasive diagnostics pinpoint where the line is failing."),
            ("Upfront quote", "You get repair options and approve a clear price."),
            ("Repair", "Your water is temporarily shut off while we repair the line."),
            ("Restore water & verify", "We restore flow and confirm the leak is fixed."),
        ],
        faqs=[
            ("What are the common signs of an underground water line leak?", "Unexplained spikes in your monthly water bill, unusually low water pressure throughout your home, or persistent puddles in your yard even when it hasn’t rained."),
            ("Do you offer trenchless water line repairs?", "Yes. When ground conditions and municipal codes allow, we use trenchless technology to repair underground water lines with minimal disruption to your landscaping."),
            ("Will my water be turned off during the repair?", "Yes, your water supply needs to be temporarily shut off during the repair. We work quickly to restore it as soon as possible."),
            ("What if the water line leak flooded my home?", "We halt the leak and secure your plumbing, and our partners at Back to Normal (BTN) manage the drying, cleanup and insurance negotiations."),
        ],
        preselect="Water Line Repair", cta_title="Secure Your Water Supply Today")

    svc("/services/commercial-plumbing", "Commercial Plumbing",
        desc="Commercial plumbing in Medina, OH: 24/7 emergency response, water heaters, restroom retrofits, sewer diagnostics, hydrojetting and backflow. 440-841-0021.",
        lead="Commercial plumbing failures mean downtime and lost revenue. Our licensed, insured technicians handle the unique demands of commercial infrastructure with professional, minimal-disruption service.",
        trail=T("Commercial Plumbing", "/services/commercial-plumbing"),
        included_intro="Dedicated support for your business.",
        included=[
            ("24/7 emergency response:", "we prioritize commercial emergencies to keep your doors open."),
            ("Commercial water heaters:", "repair and installation of high-efficiency, commercial-grade systems."),
            ("Restroom retrofits and fixture upgrades:", "high-efficiency, commercial-grade fixtures."),
            ("Main sewer diagnostics and hydrojetting:", "preventative maintenance that avoids interruptions."),
            ("Backflow testing:", "state-certified annual testing with paperwork filed for you."),
            ("Transparent pricing:", "clear estimating, with customized service agreements available."),
        ],
        signs_heading="Call Us When Your Facility Has",
        signs_intro="Don’t let these turn into downtime:",
        signs=["Recurring drain or sewer backups", "Water heaters that can’t keep up with demand",
               "Leaks, running fixtures or rising water bills", "An annual backflow test coming due", "Outdated, inefficient restroom fixtures"],
        steps=[
            ("Call or book", "We prioritize commercial emergencies, 24/7."),
            ("Assess the facility", "We diagnose the problem with minimal disruption to your operations."),
            ("Clear estimate", "Transparent pricing, with service agreements available."),
            ("Do the work", "Uniformed professionals who respect your commercial environment."),
            ("Maintain", "Routine maintenance and hydrojetting help prevent future interruptions."),
        ],
        faqs=[
            ("Do you offer 24/7 emergency commercial plumbing?", "Yes. We prioritize commercial emergencies to minimize disruption to your operations and keep your doors open."),
            ("Can you handle large commercial water heater replacements?", "Yes. Our licensed, insured team repairs and installs high-efficiency, commercial-grade water heating systems for facilities of all sizes."),
            ("Do you offer preventative maintenance plans?", "Yes. We provide routine maintenance and commercial hydrojetting to keep your facility’s plumbing flowing and prevent disruptive failures."),
            ("What if a pipe burst floods our facility?", "We dispatch immediately to stop the water. Our commercial restoration partners at Back to Normal (BTN) then handle large-scale water extraction, structural drying and insurance claims so you can reopen quickly."),
            ("Do you offer commercial financing?", "Yes. Ask about flexible commercial financing and custom payment terms when you call."),
        ],
        extra_html=btn_partner(), preselect="Commercial Plumbing", cta_title="Partner with Northeast Ohio’s Premier Plumbers")

    svc("/services/faucet-repair", "Faucet Repair",
        h1="Faucet Repair & Installation in Medina, OH",
        desc="Faucet repair and installation in Medina, OH. Fix drips and leaks, replace cartridges, or install new kitchen and bath faucets, including ones you supply.",
        lead="A dripping faucet wastes water and can slowly damage your sinks and countertops. Our licensed plumbers handle everything from replacing worn-out cartridges to installing modern kitchen and bathroom fixtures.",
        trail=T("Faucet Repair", "/services/faucet-repair"),
        included_intro="Stop the drip or upgrade your style.",
        included=[
            ("Leak and drip repair:", "worn O-rings and failing cartridges replaced."),
            ("New faucet installation:", "kitchen and bathroom fixtures mounted securely and leak-free."),
            ("Customer-supplied faucets:", "we’ll install a fixture you’ve already bought."),
            ("Fully stocked trucks:", "to fix most issues on the first visit."),
            ("Upfront pricing and a clean workspace:", "clear quotes before we begin, and a spotless finish."),
        ],
        signs_heading="When It’s Time to Repair or Replace", signs_intro="Replacement is often the best choice if your faucet is:",
        signs=["Constantly leaking or dripping", "Leaking from the base", "Heavily calcified with mineral buildup", "Simply outdated"],
        steps=[
            ("Book your visit", "Tell us about the faucet — or the new one you want installed."),
            ("Diagnose", "We find whether it’s an O-ring, cartridge, supply line or the faucet itself."),
            ("Upfront price", "Repair or replacement, you approve the cost first."),
            ("Repair or install", "We fix the leak or install your new faucet."),
            ("Test & clean up", "We check for leaks and leave your kitchen or bathroom spotless."),
        ],
        faqs=[
            ("Can a dripping faucet really increase my water bill?", "Yes. A continuous drip can waste hundreds of gallons of water over a month, causing a noticeable spike in your utility bill."),
            ("Do you install customer-supplied faucets?", "Yes. Our licensed plumbers can install fixtures you’ve already purchased, mounted securely and leak-free."),
            ("Why is water leaking from the base of my faucet?", "It’s often a worn-out O-ring or a failing internal cartridge. Our trucks carry the parts to resolve these issues on the first visit."),
            ("What if a supply line burst under my sink?", "We repair the plumbing right away, and our partners at Back to Normal (BTN) handle the water extraction, drying and insurance claim."),
        ],
        preselect="Faucet Repair / Installation", cta_title="Restore Your Kitchen & Bath Today")

    svc("/services/toilet-repair", "Toilet Repair",
        h1="Toilet Repair & Installation in Medina, OH",
        desc="Toilet repair and installation in Medina, OH. Running, leaking, clogged or wobbly toilets fixed by licensed plumbers with upfront pricing. Call 440-841-0021.",
        lead="A running, leaking or constantly clogging toilet wastes water and can damage your floor. Our licensed plumbers repair and replace toilets with clear, upfront pricing.",
        trail=T("Toilet Repair", "/services/toilet-repair"),
        todo="The live site lists “Toilet Repair/Installation” only as a form option and has no page for it. Please confirm scope (e.g. brands, whether customer-supplied toilets are installed, wax ring/flange work) before launch.",
        included_intro="Common toilet problems, fixed properly.",
        included=[
            ("Running toilets:", "fill valve, flapper and flush mechanism repair."),
            ("Leaks at the base or tank:", "seal, bolt and supply line repair."),
            ("Stubborn and recurring clogs:", "cleared — and checked for a main line problem if several fixtures are affected."),
            ("Toilet replacement and installation:", "removal of the old toilet and a secure, leak-free install."),
            ("Upfront pricing:", "you approve the cost before we start."),
        ],
        signs_heading="Signs Your Toilet Needs Service", signs_intro="Call us if your toilet:",
        signs=["Keeps running after flushing", "Leaks at the base or around the tank", "Clogs often or flushes weakly",
               "Rocks or feels loose", "Gurgles when other fixtures drain"],
        steps=[
            ("Book your visit", "Tell us what the toilet is doing."),
            ("Diagnose", "We check the tank components, seals and drain line."),
            ("Upfront price", "Repair or replacement, you approve the cost first."),
            ("Repair or install", "Our licensed plumbers complete the work."),
            ("Test & clean up", "We test several flushes, check for leaks and clean up."),
        ],
        faqs=[
            ("Why does my toilet keep running?", "A running toilet is usually caused by a worn flapper or a faulty fill valve that lets water keep flowing into the bowl. It’s a common, straightforward repair."),
            ("Why does my toilet gurgle?", "Gurgling often means air is trapped and being pushed back through the plumbing — especially when another fixture drains. If several fixtures are affected, it can be an early sign of a main sewer line problem."),
            ("Should I repair or replace my toilet?", "Many problems are simple repairs. If the bowl or tank is cracked or the toilet keeps having problems, replacement may be the better value. We give you upfront pricing on both."),
            ("Is a leak at the base of the toilet serious?", "Yes. Water leaking at the base can damage the floor underneath over time, so it’s best to have it fixed promptly."),
        ],
        preselect="Toilet Repair / Installation", cta_title="Get Your Toilet Fixed Right")

    svc("/services/garbage-disposal-repair", "Garbage Disposal Repair",
        h1="Garbage Disposal Repair in Medina, OH",
        desc="Garbage disposal repair and installation in Medina, OH. Jams, leaks and humming units fixed, or upgraded to a quieter, more powerful disposal. 440-841-0021.",
        lead="A jammed or leaking garbage disposal brings meal prep to a halt. We clear stubborn jams, fix leaks and install quieter, more powerful units to keep your kitchen flowing.",
        trail=T("Garbage Disposal Repair", "/services/garbage-disposal-repair"),
        included_intro="Repair or replace — whichever is the better value.",
        included=[
            ("Jam clearing:", "safe removal of obstructions without damaging the unit."),
            ("Leak diagnostics:", "fixing degraded seals and worn internal components."),
            ("New disposal installation:", "upgrading to quiet, powerful, durable units."),
            ("Honest repair-vs-replace advice:", "a reset, an unjamming or a new unit — whichever makes sense."),
            ("Upfront pricing:", "clear pricing and clean workmanship."),
        ],
        signs_heading="Knowing When to Repair vs. Replace", signs_intro="Call us if your disposal is:",
        signs=["Frequently jamming", "Humming but not grinding", "Making metal-on-metal grinding noises", "Leaking from the bottom casing"],
        steps=[
            ("Book your visit", "Tell us what the disposal is doing."),
            ("Diagnose", "We check for jams, seal leaks and motor problems."),
            ("Upfront price", "A reset, a repair or a new unit — you approve the cost first."),
            ("Repair or install", "We clear, fix or replace the disposal."),
            ("Test & clean up", "We run the unit and check for leaks."),
        ],
        faqs=[
            ("Why is my garbage disposal humming but not grinding?", "The motor is receiving power, but the impeller blades are jammed. Our technicians can safely clear the obstruction and reset the unit."),
            ("Can you install a more powerful garbage disposal?", "Yes. We install high-horsepower units that run quieter, last longer and handle heavier food waste without jamming."),
            ("What should I never put down the disposal?", "Cooking grease, hot oil, coffee grounds, eggshells, and fibrous foods like celery or potato peels."),
            ("Do you fix leaking garbage disposals?", "Yes. Leaks often come from degraded seals or worn internal components. We give you upfront pricing on repair versus replacement."),
        ],
        preselect="Garbage Disposal Repair / Installation", cta_title="Restore Your Kitchen’s Smooth Flow")

# ---------------------------------------------------------------- Service areas
# Live city pages are one Duda template with the city swapped (and placeholder "This is paragraph text"
# left in). Only sourced local facts are added per city; the rest is a visible TODO for the owner.
CITY_LOCAL = {
    "Medina": {
        "facts": [
            f"Our shop is right here in Medina at {BIZ['street']}, Medina OH {BIZ['zip']}.",
            "In most Medina County communities, the sewer lateral from your foundation to the street is the property owner’s responsibility, while the Medina County Sanitary Engineer maintains the public sanitary sewer.",
        ],
        "faq": ("Where is Oceanus Plumbing & Drain located?",
                f"Our shop is at {BIZ['street']}, Medina OH {BIZ['zip']}, and we’re available 24/7 at {BIZ['phone']}."),
    },
    "Brunswick": {
        "facts": [
            "The City of Brunswick notes that sewer service laterals are the property owner’s responsibility — so when the line from your house to the street cracks or fills with roots, the repair is yours to arrange.",
            "The City of Brunswick identifies cooking grease as the most common cause of private sewer lateral backups, followed by items that should never be flushed, like wipes and paper towels.",
            "Brunswick also suggests asking your insurance agent about a water backup rider, since backups can happen at any time.",
        ],
        "source": ("City of Brunswick: wet weather & flooding information", "https://brunswickohio.gov/building/wet-weather-flooding-information/"),
        "faq": ("Is the sewer line from my Brunswick home to the street my responsibility?",
                "Yes. The City of Brunswick notes that service laterals are the property owner’s responsibility. If yours is cracked, sagging or full of roots, we diagnose it with a camera inspection and repair only what the line needs."),
    },
    "Wadsworth": {"facts": []},
    "Strongsville": {"facts": []},
    "Hinckley": {"facts": []},
}
CITY_TODO = ("Add genuine {city} details before launch — neighborhoods/streets you serve most, typical jobs there "
             "(e.g. older homes with clay sewer lines), and 1–2 Google reviews from {city} customers. "
             "The live {city} page has no city-specific content (it still contains Duda placeholder text), "
             "so this page would otherwise be near-identical to the other city pages.")

def city_faqs(city):
    faqs = [
        (f"Do you offer 24/7 emergency plumbing in {city}?",
         f"Yes. Oceanus Plumbing & Drain offers 24/7 emergency plumbing across {city} and the rest of our Medina County service area. Call {BIZ['phone']} any time, day or night."),
        (f"Why is hydrojetting better than snaking for my {city} home?",
         "Snaking only pokes a hole in clogs. High-pressure hydrojetting scours the inside of your pipes, clearing grease, tree roots and stubborn blockages and restoring main lines to like-new condition."),
        (f"How do I know if my {city} property needs sewer repair?",
         "Warning signs include frequent drain backups, foul odors, or unusually lush patches of grass in your yard. We use camera inspections to diagnose the root cause before recommending a repair."),
        (f"Does my {city} business need backflow testing?",
         "The state requires annual backflow testing for commercial facilities and many residential irrigation systems. Oceanus is state-certified to perform these tests and manage your yearly compliance."),
        (f"What if a burst pipe floods my {city} home?",
         "We secure your plumbing first, then hand off to Lance and the team at Back to Normal (BTN), who handle drying, restoration and insurance claims."),
    ]
    if CITY_LOCAL[city].get("faq"):
        faqs.insert(1, CITY_LOCAL[city]["faq"])
    return faqs

def build_city(city):
    path = f"/service-areas/{slug(city)}"
    title = f"Plumber in {city}, OH | Oceanus Plumbing"
    desc = (f"Plumber in {city}, OH rated 4.9 stars on 200+ Google reviews. Sump pumps, water heaters, sewer, "
            f"hydrojetting & backflow testing. 24/7: {BIZ['phone']}.")
    trail = [("Home", "/"), ("Service Areas", "/service-areas"), (city, path)]
    faqs = city_faqs(city)
    biz = ld_business()
    biz["areaServed"] = {"@type": "City", "name": f"{city}, OH"}
    ld = [biz, ld_faq(faqs), ld_breadcrumbs(trail)]
    local = CITY_LOCAL[city]
    svc_cards = "".join(svc_card(f"{s['name']} in {city}", s["url"], SERVICE_BLURBS[s["url"]]) for s in SERVICES)
    facts = "".join(f"<li>{e(f)}</li>" for f in local["facts"])
    source = ""
    if local.get("source"):
        n, u = local["source"]
        source = f'<p style="font-size:.9rem;color:var(--muted)">Source: <a href="{u}" rel="noopener" target="_blank">{e(n)}</a></p>'
    local_html = (f"""<section class="block know-band dark" aria-labelledby="know-h"><div class="wrap know">
<div class="know-art">{ocean_art(city + ", OH")}</div>
<div><span class="eyebrow">Local knowledge</span><h2 id="know-h">Plumbing in {e(city)}: What to Know</h2><ul class="checklist">{facts}</ul>{source}</div>
</div></section>""" if facts else "")
    points = [("dollar", "Fixed upfront pricing", 'Clear quotes before we lift a tool, plus rotating seasonal <a href="/financing">discounts</a>.'),
              ("home", "Ready for Ohio seasons", "Freezing winters are hard on aging pipes and water heaters. We repair and upgrade them to keep water flowing year-round."),
              ("search", "Deep-rooted sewer solutions", "Tree roots and shifting soil damage main lines; we use camera inspections and hydrojetting to clear the toughest blockages."),
              ("shield", "Certified backflow prevention", "State-certified testing keeps commercial facilities and irrigation systems up to code."),
              ("card", "Financing & restoration", 'Flexible <a href="/financing#financing">financing</a>, and our <a href="/partners">BTN partnership</a> for severe water damage and insurance claims.')]
    o = REVIEW_DATA["overall"]
    answer = (f"Why do {e(city)} homeowners choose Oceanus Plumbing &amp; Drain? Locally owned in Medina, open 24/7, rated "
              f"{o['rating']} out of 5 across {o['count']} reviews, with upfront pricing, hydrojetting, camera inspections and state-certified backflow testing.")
    others = "".join(f'<li><a href="{u}">{e(n)}, OH</a></li>' for n, u in AREA_URLS if n != city)
    body = f"""<main id="main">
<section class="hero hero-sm"><div class="wrap"><div>
<span class="eyebrow">Trusted local plumbing &amp; drain experts</span>
<h1>Plumber in {e(city)}, OH</h1>
<p class="lead">Fast, honest, high-powered plumbing for {e(city)} homes and businesses — from water heater installs and sump pumps to hydrojetting and complex sewer excavations. Locally owned and backed by {BIZ['reviews']} five-star Google reviews.</p>
<div class="hero-actions">{call_btn()}<a class="btn btn-ghost" href="#schedule">Schedule A Service</a></div>
<a class="rating" href="{BIZ['google_reviews_url']}" rel="noopener" target="_blank"><span class="stars">★★★★★</span><span class="rating-txt">{BIZ['rating']} stars · {BIZ['reviews']} Google reviews</span></a>
</div></div></section>
{trust_strip()}
<div class="wrap"><p class="todo"><strong>TODO (owner):</strong> {e(CITY_TODO.format(city=city))}</p></div>
<section class="block"><div class="wrap">
<div class="section-head"><h2>Plumbing Services in {e(city)}</h2>
<p>Our licensed technicians handle everything from quick fixes to upgrading your property’s entire plumbing network.</p></div>
<div class="grid grid-3 svc-grid">{svc_cards}</div>
</div></section>
{local_html}
{reviews_strip(heading=f"Why {city} Property Owners Trust Oceanus", points=points, answer=answer)}
{gallery_strip(f"Oceanus Crews Serving {city}", "Real Oceanus technicians and vans on Northeast Ohio job sites.", dark=True)}
{faq_block(faqs)}
{areas_block(current=city, heading="Also Serving Nearby")}
{schedule_section(title=f"Plumbing Help in {city}, Day or Night")}
</main>"""
    write_page(path, head(title, desc, path, ld=ld) + nav(path) + crumbs(trail) + body + footer(), "0.8")

TOWN_PHOTOS = {  # live-site photos for Medina, Brunswick, Strongsville; Wikimedia Commons for the other two
    "Medina": ("Historic Medina town square storefronts", None),
    "Brunswick": ("Brunswick, Ohio", None),
    "Wadsworth": ("Raising the giant match for Wadsworth’s Blue Tip Festival downtown",
                  ("Photo: Turner00, public domain, via Wikimedia Commons", "https://commons.wikimedia.org/wiki/File:Big_match_Wadsworth_OH.jpg")),
    "Strongsville": ("Strongsville, Ohio", None),
    "Hinckley": ("Morning on Hinckley Lake",
                 ("Photo: Icebob99, CC BY-SA 4.0, via Wikimedia Commons", "https://commons.wikimedia.org/wiki/File:Hinckley_Lake_01.jpg")),
}
TOWN_BLURB = "24/7 plumbing, drain, sewer and water heater service for {c} homes and businesses."

def build_service_areas():
    path = "/service-areas"
    title = "Service Areas in Medina County, OH | Oceanus Plumbing"
    desc = "Oceanus Plumbing & Drain serves Medina, Brunswick, Wadsworth, Strongsville and Hinckley, OH with 24/7 plumbing, sewer, drain and water heater service."
    trail = [("Home", "/"), ("Service Areas", path)]
    def town_card(n, u):
        alt, credit = TOWN_PHOTOS[n]
        cr = f'<small class="photo-credit">{e(credit[0])}</small>' if credit else ""
        return (f'<a class="card svc-card town-card" href="{u}"><span class="card-pic"><img src="/assets/img/cards/{slug(n)}.jpg" alt="{e(alt)}" loading="lazy" width="720" height="540"></span>'
                f'<h3>{e(n)}, OH</h3><p>{e(TOWN_BLURB.format(c=n))}</p><span class="more">Plumber in {e(n)} <span aria-hidden="true">→</span></span></a>')
    cards = "".join(town_card(n, u) for n, u in AREA_URLS)
    credits = " · ".join(f'<a href="{c[1]}" rel="noopener" target="_blank">{e(c[0].replace("Photo: ", n + " photo: "))}</a>' for n, (_, c) in TOWN_PHOTOS.items() if c)
    ld = [ld_business(), ld_breadcrumbs(trail)]
    body = f"""<main id="main">
<section class="hero hero-sm"><div class="wrap"><div>
<span class="eyebrow">Areas we serve</span>
<h1>Plumbing Service Areas in Medina County &amp; Northeast Ohio</h1>
<p class="lead">No matter which Northeast Ohio town you call home, our licensed, fully equipped team arrives ready to handle your most critical plumbing — for homes and businesses alike.</p>
<div class="hero-actions">{call_btn()}<a class="btn btn-ghost" href="#schedule">Schedule A Service</a></div>
</div></div></section>
{trust_strip()}
<section class="block"><div class="wrap">
<div class="section-head"><h2>Choose Your Town</h2><p>We provide rapid-response plumbing and drain cleaning throughout the greater Medina and Northeast Ohio region.</p></div>
<div class="grid svc-grid town-grid">{cards}</div>
<p class="photo-credits">{credits}</p>
</div></section>
{areas_block(heading="Find Your Town on the Map")}
{gallery_strip(dark=True)}
{reviews_strip()}
{schedule_section()}
</main>"""
    write_page(path, head(title, desc, path, ld=ld) + nav(path) + crumbs(trail) + body + footer(), "0.8")

# ================================================================= CARRIED-OVER PAGES
# Sources: live /about, /team, /partners, /financing, /faqs, /contact, /blog (+ posts), legal pages.
WHY = [
    ("Upfront Pricing & Savings", "Know the exact cost before we start, with zero hidden surprises — plus rotating seasonal discounts on qualifying services."),
    (f"{BIZ['reviews']} 5-Star Customer Reviews", "Our local reputation speaks for itself. We are dedicated to doing the job right the first time."),
    ("Masters of High-Level Solutions", "From precision hydrojetting and complex sewer line repairs to high-efficiency water heater installations, we deliver lasting fixes."),
    ("Flexible Financing Options", "Essential plumbing work shouldn’t have to wait. Flexible financing plans make critical repairs and upgrades affordable."),
    ("Certified Backflow Prevention", "Fully state-certified in backflow testing and prevention for commercial facilities and residential irrigation systems."),
    ("Seamless Restoration Partnerships", "Unexpected pipe burst? We partner with Lance and the experts at Back to Normal (BTN) for water damage restoration and insurance claims."),
]
TEAM = [("Jim", "Co-Owner & Technical", "jim.jpg"), ("Mike", "Co-Owner & Commercial", "mike.jpg"),
        ("John", "Crew Member", "john.jpg"), ("Sam", "Crew Member", "sam.jpg")]
TEAM_TODO = ("Confirm the spelling of John’s name. The live /team page says “Jon”, while the rebuild brief and the headshot file say John.")

def page_hero(h1, lead, eyebrow="Oceanus Plumbing & Drain · Medina, OH", cta=True):
    acts = f'<div class="hero-actions">{call_btn()}<a class="btn btn-ghost" href="#schedule">Schedule A Service</a></div>' if cta else ""
    return f"""<section class="hero hero-sm"><div class="wrap"><div>
<span class="eyebrow">{e(eyebrow)}</span><h1>{e(h1)}</h1><p class="lead">{e(lead)}</p>{acts}
</div></div></section>"""

def simple_page(path, title, desc, trail, main_html, ld=(), priority="0.6", noindex=False, sitemap=True):
    ld = [ld_business(), ld_breadcrumbs(trail), *ld]
    html_str = head(title, desc, path, noindex=noindex, ld=ld) + nav(path) + crumbs(trail) + f'<main id="main">{main_html}</main>' + footer()
    write_page(path, html_str, priority, sitemap=sitemap)

def todo(msg):
    return f'<div class="wrap"><p class="todo"><strong>TODO (owner):</strong> {e(msg)}</p></div>'

def cards(items, cols=2):
    """Icon feature list, styled like the live 'Why Choose Oceanus' section."""
    return f'<div class="features grid grid-{cols}">' + "".join(
        f'<div class="feature">{icon(icon_for(t + " " + d) if icon_for(t) == "check" else icon_for(t), "ico ico-lg")}<div><h3>{e(t)}</h3><p>{e(d)}</p></div></div>'
        for t, d in items) + "</div>"

def team_cards():
    return '<div class="team">' + "".join(
        f'<figure class="team-card"><img src="/assets/img/{img}" alt="{n}, {r} at Oceanus Plumbing &amp; Drain" loading="lazy" width="400" height="600"><figcaption><strong>{n}</strong>{r}</figcaption></figure>'
        for n, r, img in TEAM) + "</div>"

PROCESS = [  # each step kept to ~85 characters so the cards read evenly
    ("Get in Touch", "Call or book online. We prioritize your request and give you a clear arrival window."),
    ("Expert Diagnosis", "Jim, John, Mike or one of our technicians inspects your system to pinpoint the issue."),
    ("Upfront Pricing", "You get a transparent, fixed-price quote and approve the cost before any work begins."),
    ("Specialist Repair", "Our licensed plumbers complete the work with quality components and modern equipment."),
    ("Cleanup", "We test the system and leave your home clean. Water damage goes to our partners at BTN."),
    ("5-Star Service", "We follow up after every job to make sure your water is flowing perfectly again."),
]
def card_img(u):
    """Real job photo for a service URL (thumbs in /assets/img/cards, one per service)."""
    return f"/assets/img/cards/{u.rstrip('/').rsplit('/', 1)[-1]}.jpg"

def svc_card(n, u, b, label="Learn More", subs=None):
    pic = f'<span class="card-pic"><img src="{card_img(u)}" alt="" loading="lazy" width="720" height="540"></span>'
    sub_html = ""
    if subs:
        sub_html = '<span class="card-subs">' + "".join(f'<span>{e(sn)}</span>' for sn, _ in subs) + "</span>"
    return f'<a class="card svc-card" href="{u}">{pic}<h3>{e(n)}</h3><p>{e(b)}</p>{sub_html}<span class="more">{label} <span aria-hidden="true">→</span></span></a>'

def steps_html(steps):
    return '<ol class="steps">' + "".join(
        f'<li>{icon(icon_for(t), "ico ico-lg")}<span class="step-n">Step {i}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>'
        for i, (t, d) in enumerate(steps, 1)) + "</ol>"

def build_about():
    path = "/about"
    trail = [("Home", "/"), ("About", path)]
    main = f"""{page_hero("About Oceanus Plumbing & Drain", "Delivering clear pipes, transparent pricing and total peace of mind to Medina County and beyond.")}
{trust_strip()}
<section class="block"><div class="wrap split">
<div><span class="eyebrow">Our story</span><h2>Locally Owned. Expertly Driven.</h2>
<p>At Oceanus Plumbing &amp; Drain, we pride ourselves on being a locally owned and operated business dedicated to serving the Northeast Ohio community.</p>
<p>Named after the legendary Titan of the sea, our company was built by Jim, John and Mike on the principles of power, flow and unmatched reliability.</p>
<p>We believe in transparency, integrity and building long-lasting relationships with our clients — which is why we don’t just treat plumbing symptoms; we blast away the root of the problem.</p>
<p><a href="/team">Meet the team →</a></p></div>
<div class="mascot-ride" aria-hidden="false"><img src="/assets/img/hero.png" alt="Oceanus riding a wave on an Oceanus Plumbing &amp; Drain service van" loading="lazy" width="918" height="1152"></div>
</div></section>
<section class="block dark standard"><div class="wrap">
<div class="section-head"><h2>Setting the Standard in Plumbing &amp; Drain</h2>
<p>Our team of skilled professionals handles both residential and commercial needs with precision. Instead of generic fixes, we specialize in solutions that protect your property’s infrastructure.</p></div>
<div class="grid svc-grid">{svc_card("Advanced Drain & Sewer Mastery", "/services/drains", "Beyond snaking: high-pressure hydrojetting and sewer repairs that clear your lines for good.")}{svc_card("Certified Backflow Prevention", "/services/backflow-testing", "Keeping commercial facilities compliant and irrigation systems running safely year-round.")}{svc_card("Water Heater Expertise", "/services/water-heaters", "Safe, reliable and efficient hot water, with expert repair and installation services.")}</div></div></div></section>
{gallery_strip("Meet the Crew in Action", "Jim, Mike, John and Sam on real Northeast Ohio job sites.", share=True)}
<section class="block why dark"><div class="wrap"><div class="section-head"><h2>Why Choose Oceanus Plumbing &amp; Drain?</h2></div>{cards(WHY)}</div></section>
{reviews_strip()}
<section class="block process alt"><div class="wrap"><div class="section-head"><span class="eyebrow">Our process</span><h2>What to Expect</h2></div>{steps_html(PROCESS)}</div></section>
{schedule_section()}"""
    simple_page(path, "About Oceanus Plumbing | Medina County Plumbers",
                "Meet Oceanus Plumbing & Drain: a locally owned Medina plumbing company built by Jim, John and Mike, rated 4.9 stars on 200+ Google reviews.",
                trail, main, ld=[{"@context": "https://schema.org", "@type": "AboutPage", "url": DOMAIN + path}])

def build_team():
    path = "/team"
    trail = [("Home", "/"), ("About", "/about"), ("Team", path)]
    main = f"""{page_hero("Meet the Oceanus Team", "Expertise, reliability and precision. Meet the professionals dedicated to keeping your systems flowing smoothly.")}
{todo(TEAM_TODO)}
<section class="block"><div class="wrap">{team_cards()}</div></section>
{gallery_strip("The Team on the Job", "Our crew and our ocean-blue vans, out in Medina County every day.", share=True, dark=True)}
<section class="block alt why"><div class="wrap"><div class="section-head"><h2>Why Choose Oceanus Plumbing &amp; Drain?</h2>
<p>Named after the Titan of the sea, our locally owned team brings power and precision to every job.</p></div>{cards(WHY)}</div></section>
{reviews_strip()}
{schedule_section()}"""
    simple_page(path, "Meet the Team | Oceanus Plumbing & Drain",
                "Meet the Oceanus Plumbing & Drain team, led by co-owners Jim and Mike. Hydrojetting, sewer repair, water heaters and backflow testing in Medina, OH.",
                trail, main)

PARTNERS = [  # copy verbatim from live /partners; colours sampled from each partner's own logo
    {"id": "btn-restoration", "kind": "Premier Restoration Partner", "name": "Back to Normal (BTN) Restoration Group LLC",
     "tag": "Seamless Water Damage Mitigation & Direct Insurance Claim Assistance", "url": "https://www.btnrestoration.com/",
     "logo": ("/assets/img/partners/btn.webp", 1563, 727, "Back to Normal Restoration Group LLC logo with orange-blue flame icon and blue text"),
     "a": "#1d4f9c", "b": "#f39a26", "logo_bg": "#ffffff",
     "paras": ["Because standard homeowner insurance policies rarely cover routine plumbing maintenance, navigating claims for sudden freak accidents like burst pipes can be overwhelming.",
               "We partner directly with Lance and the expert team at BTN. As soon as our technicians secure your plumbing system, we seamlessly transition the mitigation process to BTN, ensuring your property is dried, protected, and completely restored with zero added stress."],
     "feats": [("clock", "Emergency Handoff"), ("clipboard", "Direct Insurance Claim Advocacy"), ("home", "Commercial & Residential Scale")]},
    {"id": "fortune-comfort", "kind": "Premier HVAC Partner", "name": "Fortune Comfort",
     "tag": "Comprehensive Heating & Cooling Solutions", "url": "https://www.fortunecomfort.com/",
     "logo": ("/assets/img/partners/fortune.png", 446, 222, "Fortune Comfort logo with smiling cat mascot and text Heating & Cooling in green and pink"),
     "a": "#2f8a3c", "b": "#e2457e", "logo_bg": "#ffffff",
     "paras": ["Keeping your home’s climate perfectly balanced goes hand-in-hand with a high-functioning plumbing system. That’s why we trust Fortune Comfort for all HVAC needs.",
               "Currently rebranding from SFM Heating & Cooling, they are bringing their stellar local reputation under an exciting new banner. Whether you are upgrading to a high-efficiency water heater with Oceanus or need seasonal A/C maintenance, Fortune Comfort delivers the same level of clean, reliable service you expect from our team."],
     "feats": [("home", "Full-Service HVAC"), ("people", "Trusted Local Experts"), ("check", "Seamless System Upgrades")]},
    {"id": "right-now-contracting", "kind": "Premier Remodeling Partner", "name": "Right Now Contracting",
     "tag": "Expert Kitchen & Bath Remodeling", "url": "https://www.rightnowcontractingservices.com/",
     "logo": ("/assets/img/partners/rightnow.webp", 260, 188, "Logo for Right Now Contracting Services with a black circle, red roof line, and white hammer graphic"),
     "a": "#c8202f", "b": "#151515", "logo_bg": "#151515",
     "paras": ["A beautiful new bathroom or kitchen starts with flawless plumbing behind the walls. While Oceanus handles the complex rough-in plumbing, hydrojetting for clear lines, and appliance installations, Right Now Contracting brings your ultimate design vision to life.",
               "As our preferred kitchen and bath remodeling partner, they specialize in high-end, durable transformations that perfectly complement our expert plumbing foundations."],
     "feats": [("home", "Kitchen & Bath Design"), ("wrench", "Coordinated Rough-Ins"), ("star", "High-End Finishes")]},
    {"id": "urus-sewer-drain", "kind": "Trusted Industry Colleague", "name": "Urus Sewer & Drain",
     "tag": "Locally Owned Drain Care Specialists", "url": "https://www.urusdrains.com/",
     "logo": ("/assets/img/partners/urus.png", 199, 76, "Urus Sewer and Drains logo with a green house, blue gear, and blue-green text"),
     "a": "#1f78c1", "b": "#62a832", "logo_bg": "#ffffff",
     "paras": ["We believe a rising tide lifts all boats. While Oceanus focuses heavily on complex sewer repairs and commercial backflow testing throughout Northeast Ohio, we proudly recognize Urus Sewer & Drain as a highly trusted colleague in the industry.",
               "As a locally owned company, they share our dedication to the Medina community, ensuring homeowners always have access to quality, honest drain care when they need it most."],
     "feats": [("pin", "Locally Owned & Operated"), ("people", "Community Focused"), ("drop", "Reliable Drain Service")]},
]
PARTNER_FAQS = [
    ("If a pipe bursts in my home, who do I call first — the plumber or the restoration company?",
     "Always call Oceanus Plumbing & Drain at 440-841-0021 first to stop the active water source. You can’t begin drying or restoring a home until the plumbing failure is resolved. We dispatch a licensed plumber to contain the leak and make the repair, then notify Lance and the team at Back to Normal (BTN) to start the restoration."),
    ("Does Oceanus handle my insurance claim for water damage?",
     "Most routine plumbing repairs aren’t covered by home insurance, but sudden and accidental damage like a burst pipe often is. Oceanus provides detailed documentation for the plumbing repair, while BTN Restoration handles the water damage mitigation and communicates directly with your insurance adjuster."),
    ("Can I use BTN Restoration for commercial properties in Medina?",
     "Yes. Both Oceanus and BTN Restoration handle commercial facilities — from commercial plumbing and annual backflow testing to large-scale water extraction and property restoration."),
    ("Why does Oceanus recommend partners instead of doing restoration in-house?",
     "Water damage restoration, mold remediation and structural drying require different certifications, tools and insurance workflows. Partnering with specialists like BTN means you get the best expertise in both fields."),
]

def partner_block(i, p):
    src, w, h, alt = p["logo"]
    feats = "".join(f'<li>{icon(ic, "ico")}<span>{e(t)}</span></li>' for ic, t in p["feats"])
    paras = "".join(f"<p>{e(x)}</p>" for x in p["paras"])
    flip = " pt-flip" if i % 2 else ""
    return f"""<article class="pt{flip}" id="{p['id']}" style="--pt-a:{p['a']};--pt-b:{p['b']};--pt-logo-bg:{p['logo_bg']}">
<div class="pt-brand"><div class="pt-logo"><img src="{src}" alt="{e(alt)}" loading="lazy" width="{w}" height="{h}"></div>
<a class="btn pt-btn" href="{p['url']}" rel="noopener" target="_blank">Visit {e(p['name'].split(' (')[0])} <span aria-hidden="true">↗</span></a></div>
<div class="pt-body"><span class="pt-kind">{e(p['kind'])}</span><h2>{e(p['name'])}</h2><p class="pt-tag">{e(p['tag'])}</p>{paras}
<ul class="pt-feats">{feats}</ul></div>
</article>"""

def build_partners():
    path = "/partners"
    trail = [("Home", "/"), ("About", "/about"), ("Partners", path)]
    blocks = "".join(partner_block(i, p) for i, p in enumerate(PARTNERS))
    jump = "".join(f'<a href="#{p["id"]}" style="--pt-a:{p["a"]}"><img src="{p["logo"][0]}" alt="" width="{p["logo"][1]}" height="{p["logo"][2]}" loading="lazy"{" class=dark" if p["logo_bg"] != "#ffffff" else ""}><span>{e(p["kind"])}</span></a>' for p in PARTNERS)
    main = f"""{page_hero("Our Partners", "Clear pipes. Complete recovery. Total peace of mind. When the unexpected strikes, we partner with trusted local experts to protect and restore your home from start to finish.")}
<section class="block partners"><div class="wrap">
<div class="section-head center"><h2>Our Preferred Partners</h2><p>Local specialists we trust with the work that comes before and after the plumbing.</p></div>
<nav class="pt-jump" aria-label="Partners">{jump}</nav>
{blocks}
</div></section>
{faq_block(PARTNER_FAQS)}
{schedule_section()}"""
    simple_page(path, "Partners | Oceanus Plumbing & Drain",
                "Oceanus Plumbing & Drain partners with Back to Normal (BTN) Restoration in Medina, OH: we fix the plumbing emergency, BTN handles water damage and claims.",
                trail, main, ld=[ld_faq(PARTNER_FAQS)])

COUPONS = [  # descriptions corrected: live page has the $85 and $100 descriptions swapped
    ("$30 off", "Drain Cleaning", "Great for clearing clogs and restoring smooth flow to your sinks and tubs.", "/services/drains/drain-cleaning"),
    ("$50 off", "Plumbing Service", "Flexible savings for general repairs, leaks and fixture installations.", "/services"),
    ("$85 off", "Hydrojetting", "Premier solution for heavily blocked sewer lines and stubborn debris.", "/services/drains/hydro-jetting"),
    ("$100 off", "Water Heater", "Upgrade to a reliable, efficient hot water system for your entire home.", "/services/water-heaters"),
]
WISETACK_URL = "https://wisetack.us/#/8wxeard/prequalify"
WISETACK_DISCLOSURE = ("*All financing is subject to credit approval. Your terms may vary. Payment options through Wisetack are provided by our lending partners. "
    "For example, a $5,500 purchase could cost $253.54 per month for 24 months, based on a 9.9% APR, or $1,833.33 per month for 3 months, based on a 0% APR. "
    "Offers range from 0 to 35.9% APR based on amount requested and creditworthiness. Not all merchants and lending partners participate in 0% interest programs. "
    "Terms range from 3 - 120 months and may vary based on merchant, lending partner, or transaction size. State interest rate caps may apply. "
    "No prepaid finance charges or participation fees. See additional terms at wisetack.com/faqs.")
FIN_FAQS = [
    ("Can I use financing for major projects like sewer line repairs or hydrojetting?", "Yes. We recommend financing for high-priority, extensive projects like full sewer line repairs, comprehensive hydrojetting and new water heater installations, so you can resolve critical issues before they cause further damage."),
    ("How does the financing approval process work?", "The application is fast, paperless, and can be completed from your smartphone or with our technicians on-site, so we can begin your repair without delay."),
    ("Do you accept insurance for sudden water damage or pipe bursts?", "Most standard plumbing repairs aren’t covered by homeowner’s insurance, but sudden events like a burst pipe that causes flooding often are. In those situations we work with our restoration partner, Back to Normal (BTN), so both your plumbing and your property are restored."),
    ("Can I use financing for commercial backflow testing?", "Yes. For commercial clients and property managers in Medina who need annual backflow testing and certification, we can structure custom payment terms to fit your facility’s budget."),
    ("Can I combine a seasonal coupon with a financing plan?", "In most cases, yes. Mention both your coupon and your interest in financing when you call, and our team will structure the most cost-effective solution."),
]

COUPON_ICONS = json.load(open(ROOT / "content" / "coupon-icons.json", encoding="utf-8"))  # live /financing icons
COUPON_ICON_KEYS = ["drain", "wrench", "hydrojet", "heater"]

def coupon_svg(amount, title, desc, key):
    """Stand-alone coupon graphic (also the downloadable file). System fonts only, so it renders the same as an <img>."""
    import textwrap
    amt = amount.replace(" off", "")
    lines = textwrap.wrap(desc, 44)[:3]
    desc_t = "".join(f'<tspan x="330" dy="{0 if k == 0 else 30}">{e(l)}</tspan>' for k, l in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 560" width="1000" height="560" role="img" aria-label="{e(amount)} {e(title)} coupon from Oceanus Plumbing &amp; Drain">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#022e6f"/><stop offset="1" stop-color="#0765b3"/></linearGradient>
<clipPath id="c"><rect width="1000" height="560" rx="30"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="1000" height="560" fill="url(#g)"/>
<path d="M0 470 C120 430 240 430 360 470 S600 510 720 470 960 430 1000 455 V560 H0Z" fill="#1687bf" opacity=".55"/>
<path d="M0 500 C150 470 270 470 400 500 S650 530 780 500 1000 480 1000 490 V560 H0Z" fill="#b1e9e8" opacity=".9"/>
<rect x="0" y="0" width="270" height="560" fill="#060f4a" opacity=".55"/></g>
<rect x="16" y="16" width="968" height="528" rx="20" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="3" stroke-dasharray="14 10"/>
<line x1="270" y1="40" x2="270" y2="520" stroke="#fff" stroke-opacity=".6" stroke-width="3" stroke-dasharray="10 10"/>
<circle cx="135" cy="230" r="92" fill="#fff"/>
<svg x="75" y="170" width="120" height="120" viewBox="0 0 100 100" fill="#060f4a">{COUPON_ICONS[key]}</svg>
<text x="135" y="380" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="30" font-weight="700" fill="#b1e9e8">OCEANUS</text>
<text x="135" y="410" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="15" font-weight="700" letter-spacing="2" fill="#fff">PLUMBING &amp; DRAIN</text>
<text x="330" y="105" font-family="Arial, Helvetica, sans-serif" font-size="20" font-weight="700" letter-spacing="4" fill="#b1e9e8">LIMITED TIME OFFER</text>
<text x="326" y="215" font-family="Georgia, 'Times New Roman', serif" font-size="120" font-weight="700" fill="#fff">{e(amt)}<tspan font-size="56" dx="14" fill="#f4b730">OFF</tspan></text>
<text x="330" y="280" font-family="Georgia, 'Times New Roman', serif" font-size="44" font-weight="700" fill="#fff">{e(title)}</text>
<text x="330" y="330" font-family="Arial, Helvetica, sans-serif" font-size="22" fill="#d6eaf8">{desc_t}</text>
<text x="330" y="455" font-family="Arial, Helvetica, sans-serif" font-size="24" font-weight="700" fill="#fff">Call {BIZ['phone']} · oceanusohio.com</text>
</svg>"""

def build_financing():
    path = "/financing"
    trail = [("Home", "/"), ("About", "/about"), ("Financing", path)]
    cdir = OUT / "assets" / "img" / "coupons"
    cdir.mkdir(parents=True, exist_ok=True)
    cards_html = []
    for (a, t, d, u), key in zip(COUPONS, COUPON_ICON_KEYS):
        cslug = slug(t)
        (cdir / f"{cslug}.svg").write_text(coupon_svg(a, t, d, key), encoding="utf-8")
        amt = a.replace(" off", "")
        cards_html.append(
            f'<button type="button" class="coupon" id="coupon-{cslug}" data-coupon="{cslug}" data-title="{e(amt)} off {e(t)}" '
            f'aria-haspopup="dialog" aria-label="View and download the {e(amt)} off {e(t)} coupon">'
            f'<span class="coupon-ico"><svg viewBox="0 0 100 100" aria-hidden="true">{COUPON_ICONS[key]}</svg></span>'
            f'<span class="coupon-amt">{e(amt)}<small>OFF</small></span><span class="coupon-t">{e(t)}</span>'
            f'<span class="coupon-d">{e(d)}</span><span class="btn btn-primary coupon-cta">Claim Offer →</span></button>')
    feats = [("Interest-Free Plans:", "Pay in manageable installments without extra charges during promotional periods."),
             ("Custom Terms:", "Choose a repayment schedule that perfectly suits your lifestyle and budget."),
             ("Quick, Simple Approval:", "Experience a streamlined process with no lengthy forms or stressful waiting periods."),
             ("Start Now, Pay Later:", "Get essential plumbing work done immediately without the burden of large upfront costs.")]
    fl = "".join(f'<li><span class="wt-check" aria-hidden="true">{icon("check")}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>' for t, d in feats)
    main = f"""{page_hero("Plumbing Solutions Made Affordable", "Whether you need emergency sewer repair, commercial backflow testing or routine hydrojetting, our flexible payment options and discounts help protect your home from financial strain.")}
{trust_strip()}
<section class="block coupons-band" id="coupons"><div class="wrap">
<div class="section-head center"><span class="eyebrow eyebrow-pill">Limited time offers</span><h2>Unlock Great Savings with Our Exclusive Coupons</h2>
<p>Premium plumbing solutions shouldn’t come with a premium price tag. Tap a coupon to enlarge it, download it, or send it to someone.</p></div>
{todo("Add coupon terms before launch (expiry date, one per visit?, minimum job size, exclusions). The live site lists none, so the coupon graphics carry no terms. Also confirm these 4 offers are still current.")}
<div class="coupons">{"".join(cards_html)}</div>
</div></section>
<dialog class="coupon-dlg" id="coupon-dlg" aria-labelledby="coupon-dlg-h">
<form method="dialog" class="coupon-x"><button aria-label="Close">×</button></form>
<h2 id="coupon-dlg-h" class="visually-hidden">Coupon</h2>
<img class="coupon-big" src="" alt="" width="1000" height="560">
<div class="coupon-acts">
<button type="button" class="btn btn-primary" data-act="download">{icon("clipboard")}Download</button>
<button type="button" class="btn btn-sky" data-act="share">{icon("people")}Send to someone</button>
<a class="btn btn-outline" data-act="email" href="mailto:">{icon("mail")}Email it</a>
<button type="button" class="btn btn-outline" data-act="copy">Copy link</button>
</div><p class="coupon-note" aria-live="polite">Show this coupon or mention it when you call {BIZ['phone']}.</p>
</dialog>
<section class="wisetack-band" id="financing" aria-labelledby="wt-h"><div class="wrap">
<div class="wt-copy">
<h2 id="wt-h"><span class="line">Flexible Financing</span> <span class="line">Start Now, Pay Later</span></h2>
<p>We have partnered with <strong>Wisetack</strong> to offer seamless, stress-free payment plans for your major plumbing projects.</p>
<p><strong>Our flexible payment options include:</strong></p>
<ul class="wt-list">{fl}</ul>
<p class="wt-kicker">Fix Now, Pay Later. Get Prequalified in Minutes with Zero Impact to Your Credit Score!</p>
<a class="wt-card" href="{WISETACK_URL}" rel="noopener" target="_blank"><span>Pay over time with monthly financing</span><img src="/assets/img/brand/wisetack-logo.svg" alt="Wisetack" width="126" height="22"></a>
<p class="wt-legal">{e(WISETACK_DISCLOSURE)}</p>
</div>
<div class="wt-art"><img src="/assets/img/media/financing-image.png" alt="Oceanus plumber in a hard hat fitting new sewer pipe" width="900" height="900" loading="lazy"></div>
</div></section>
{faq_block(FIN_FAQS)}
{schedule_section()}"""
    simple_page(path, "Financing & Coupons | Oceanus Plumbing & Drain",
                "Plumbing coupons and flexible Wisetack financing from Oceanus Plumbing & Drain in Medina, OH. Fix now, pay later on water heaters, sewer repair and more.",
                trail, main, ld=[ld_faq(FIN_FAQS)])

SITE_FAQS = [
    ("What are your primary plumbing specialties?", "We handle a wide range of plumbing issues, and specialize in comprehensive sewer repair, high-pressure hydrojetting, water heater repair and installation, and certified backflow testing and prevention."),
    ("What is hydrojetting, and why would I need it instead of traditional snaking?", "Snaking is great for minor, localized clogs. If your sewer line is backed up with years of grease, scale or tree roots, snaking only punches a temporary hole through the blockage. Hydrojetting uses highly pressurized water to scrub the entire interior of your pipes clean, restoring them to like-new condition."),
    ("Do I really need annual backflow testing?", "If you own a commercial facility or have a residential irrigation system, yes. Ohio requires annual testing so contaminated water can’t flow back into the clean municipal supply. Oceanus is state-certified to perform backflow testing, repairs and prevention."),
    ("How do I know if I need a new water heater or just a repair?", "If your water heater is over 10 years old, leaking from the tank base, or producing rusty water, it’s generally time for a replacement. If it’s a newer unit producing less hot water, a repair or thermostat adjustment may be all you need. Our technicians give you an honest on-site diagnosis."),
    ("My basement flooded from a burst pipe. Do you handle insurance claims and water damage cleanup?", "Our priority is stopping the leak and fixing the plumbing. Standard wear-and-tear usually isn’t covered by insurance, but sudden events like a burst pipe often are. For cleanup and restoration we partner with Back to Normal (BTN); Lance and his team mitigate the water damage, handle the insurance claim and restore your home."),
    ("Do you offer financing for major plumbing repairs?", "Yes. We partner with Wisetack to offer flexible payment plans, including interest-free options and custom terms, so you can tackle projects like a sewer line replacement or new water heater without a large upfront cost."),
    ("Are you available for emergencies?", f"Yes. We’re open 24 hours a day, 7 days a week. Call {BIZ['phone']} any time."),
    ("What areas do you serve?", "Medina, Brunswick, Wadsworth, Strongsville, Hinckley and the surrounding Medina County and Northeast Ohio area."),
]

def build_faqs():
    path = "/faqs"
    trail = [("Home", "/"), ("About", "/about"), ("FAQs", path)]
    names = {}
    for sv in SERVICES:
        names[sv["url"]] = sv["name"]
        for n, u in sv["children"]:
            names[u] = n
    for n, u in AREA_URLS:
        names[u] = f"{n}, OH"
    names["/financing"] = "Financing & Coupons"
    names["/partners"] = "Restoration Partners"
    have = lambda u: FAQ_COUNTS.get(u, 0) > 0 and u != path
    # Each general question gets a jump button to the most relevant page's FAQ section.
    more = []
    for q, a in SITE_FAQS:
        target = None
        for rx, url in _FAQ_RX:
            base = url.split("#")[0]
            if base in names and have(base) and rx.search(q + " " + a):
                target = base
                break
        more.append((f"More {names[target]} questions", f"{target}#faqs") if target else None)
    def btn(u):
        n = FAQ_COUNTS.get(u, 0)
        return (f'<li><a class="faq-jump" href="{u}#faqs"><span class="fj-name">{e(names[u])}</span>'
                f'<span class="fj-count">{n} question{"s" if n != 1 else ""}</span><span class="fj-go" aria-hidden="true">→</span></a></li>')
    groups = []
    for sv in SERVICES:
        urls = [u for u in [sv["url"]] + [c for _, c in sv["children"]] if have(u)]
        if urls:
            groups.append((sv["name"], urls))
    singles = [g for g in groups if len(g[1]) == 1]
    multi = [g for g in groups if len(g[1]) > 1]
    blocks = "".join(f'<div class="fj-group"><h3>{e(t)}</h3><ul class="fj-list">{"".join(btn(u) for u in us)}</ul></div>' for t, us in multi)
    blocks += f'<div class="fj-group"><h3>More Services</h3><ul class="fj-list">{"".join(btn(us[0]) for _, us in singles)}</ul></div>'
    blocks += f'<div class="fj-group"><h3>Service Areas</h3><ul class="fj-list">{"".join(btn(u) for _, u in AREA_URLS if have(u))}</ul></div>'
    blocks += f'<div class="fj-group"><h3>Financing &amp; Partners</h3><ul class="fj-list">{"".join(btn(u) for u in ["/financing", "/partners"] if have(u))}</ul></div>'
    main = f"""{page_hero("Plumbing FAQs", "Answers to the questions Medina homeowners and businesses ask us most.")}
{faq_block(SITE_FAQS, heading="Frequently Asked Questions", more=more)}
<section class="block dark fj-band" aria-labelledby="fj-h"><div class="wrap">
<div class="section-head center"><h2 id="fj-h">Jump to Questions by Topic</h2><p>Every service, town and financing page has its own FAQs. Pick a topic to go straight to its questions.</p></div>
<div class="fj-groups">{blocks}</div></div></section>
{schedule_section()}"""
    simple_page(path, "Plumbing FAQs | Oceanus Plumbing & Drain Medina",
                "Answers to common plumbing questions from Medina’s Oceanus Plumbing team: hydrojetting, sewer repair, backflow testing, water heaters, financing and more.",
                trail, main, ld=[ld_faq(SITE_FAQS)])

def build_contact():
    path = "/contact"
    trail = [("Home", "/"), ("Contact", path)]
    after = [("Quick Confirmation", "Our local Medina dispatch team reaches out to confirm your details and lock in your appointment time."),
             ("On-the-Way Alerts", "You’ll get a notification when your plumber is en route — look out for our ocean-blue wrapped trucks."),
             ("Upfront Pricing", "We diagnose the issue and give you clear pricing and financing options before any work begins."),
             ("Expert Repair", "Our licensed team gets the job done right."),
             ("Spotless Clean Up", "We respect your property and leave our workspace clean."),
             ("Follow-Up", "We follow up by text to make sure you’re satisfied.")]
    main = f"""{page_hero("Contact Oceanus Plumbing & Drain", "Delivering clear pipes, transparent pricing and total peace of mind to Medina County and beyond. Call us 24/7 or send a service request.")}
{schedule_section(lead="Tell us what’s going on and attach a photo if you can. Our local team will get back to you as soon as possible — or call us any time, day or night.")}
<section class="block contact-band" aria-labelledby="reach-h"><div class="wrap">
<div class="section-head center"><h2 id="reach-h">Other Ways to Reach Us</h2></div>
<div class="contact-cards">
<a class="contact-card" href="tel:{BIZ['tel']}"><span class="cc-ico">{icon('phone', 'ico')}</span><h3>Call 24/7</h3><p class="cc-val">{BIZ['phone']}</p><p>Open 24 hours, 7 days a week. 24/7 emergency plumbing available.</p><span class="cc-go">Call now →</span></a>
<a class="contact-card" href="mailto:{BIZ['email']}"><span class="cc-ico">{icon('mail', 'ico')}</span><h3>Email</h3><p class="cc-val">{BIZ['email']}</p><p>For non-urgent questions and quotes.</p><span class="cc-go">Send an email →</span></a>
<a class="contact-card" href="https://www.google.com/maps/search/?api=1&amp;query=Oceanus+Plumbing+%26+Drain+2351+Pearl+Rd+Medina+OH+44256" rel="noopener" target="_blank"><span class="cc-ico">{icon('pin', 'ico')}</span><h3>Visit</h3><p class="cc-val">{e(BIZ['street'])}<br>{BIZ['city']}, {BIZ['region']} {BIZ['zip']}</p><p>Our shop in Medina, Ohio.</p><span class="cc-go">Get directions →</span></a>
</div></div></section>
<section class="block process dark"><div class="wrap"><div class="section-head"><h2>What Happens After I Submit?</h2></div>{steps_html(after)}
<p style="margin-top:18px">If we find severe water damage, we’ll connect you with our restoration partner, <a href="/partners#btn-restoration">Back to Normal (BTN)</a>, for cleanup.</p></div></section>
{gallery_strip("Look for the Ocean-Blue Vans", "This is who shows up at your door: real Oceanus technicians in Oceanus shirts and wrapped vans.")}"""
    simple_page(path, "Contact Oceanus Plumbing & Drain | Medina, OH",
                "Contact Oceanus Plumbing & Drain in Medina, OH. Call 24/7 at 440-841-0021, email support@oceanusohio.com, or schedule service online with photos.",
                trail, main, ld=[{"@context": "https://schema.org", "@type": "ContactPage", "url": DOMAIN + path}], priority="0.7")

# ---------------------------------------------------------------- Blog
SKIP_POSTS = {  # redirected per the brief; porting it too would shadow the 301
    "water-heater-repair-upgrades-in-northeast-ohio",
}
POST_SERVICES = [("sump", "/services/sump-pumps", "Sump Pump Services"), ("water-heater", "/services/water-heaters", "Water Heater Services"),
                 ("hot-water", "/services/water-heaters", "Water Heater Services"), ("sewer", "/services/sewer", "Sewer Services"),
                 ("hydrojet", "/services/drains/hydro-jetting", "Hydro-Jetting"), ("drain", "/services/drains", "Drain Cleaning"),
                 ("backflow", "/services/backflow-testing", "Backflow Testing"), ("business", "/services/commercial-plumbing", "Commercial Plumbing")]

def load_posts():
    import glob as _g
    posts = [json.load(open(f, encoding="utf-8")) for f in _g.glob(str(ROOT / "content" / "blog" / "*.json"))]
    return sorted([p for p in posts if p["slug"] not in SKIP_POSTS], key=lambda p: p["date"], reverse=True)

def fmt_date(d):
    import datetime
    return datetime.date.fromisoformat(d).strftime("%B %-d, %Y")

def build_blog():
    posts = load_posts()
    for i, p in enumerate(posts):
        path = "/" + p["slug"]
        trail = [("Home", "/"), ("Blog", "/blog"), (p["h1"], path)]
        title = p["title"]
        if "Oceanus" not in title and len(title) + 19 <= 65:
            title += " | Oceanus Plumbing"
        rel = []
        for kw, u, n in POST_SERVICES:
            if kw in p["slug"] and u not in [r[0] for r in rel]:
                rel.append((u, n))
        rel_html = "".join(f'<a class="btn btn-primary" href="{u}">{e(n)}</a> ' for u, n in rel[:3])
        nxt = posts[i - 1] if i > 0 else None
        prv = posts[i + 1] if i + 1 < len(posts) else None
        pager = (f'<a href="/{prv["slug"]}">← {e(prv["h1"])}</a>' if prv else "<span></span>") + \
                (f'<a href="/{nxt["slug"]}" style="text-align:right">{e(nxt["h1"])} →</a>' if nxt else "")
        ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["h1"], "datePublished": p["date"],
               "dateModified": p["date"], "image": DOMAIN + p["image"] if p["image"].startswith("/") else p["image"],
               "description": p["description"], "mainEntityOfPage": DOMAIN + path,
               "author": {"@type": "Organization", "name": BIZ["name"], "url": DOMAIN + "/"},
               "publisher": {"@id": f"{DOMAIN}/#business"}}]
        if p["faqs"]:
            ld.append(ld_faq(p["faqs"]))
        main = f"""<article>
<section class="hero hero-sm"><div class="wrap"><div>
<span class="eyebrow">By Oceanus Plumbing &amp; Drain · <time datetime="{p['date']}">{fmt_date(p['date'])}</time></span>
<h1>{e(p['h1'])}</h1>
<div class="hero-actions">{call_btn()}<a class="btn btn-ghost" href="#schedule">Schedule A Service</a></div>
</div></div></section>
<div class="wrap prose">
<img class="post-img" src="{p['image']}" alt="{e(p['h1'])}" width="1200" height="675">
{p['body']}
{('<div class="post-related"><h2>Related Services</h2><p>' + rel_html + '</p></div>') if rel_html else ''}
</div>
</article>
{faq_block(p['faqs']) if p['faqs'] else ''}
<nav class="wrap post-pager" aria-label="More posts">{pager}</nav>
{schedule_section()}"""
        simple_page(path, title, p["description"], trail, main, ld=ld, priority="0.6")
    # index
    items = "".join(f'<a class="card post-card" href="/{p["slug"]}"><img src="{p["image"]}" alt="" loading="lazy" width="600" height="338">'
                    f'<p class="post-meta">{fmt_date(p["date"])}</p><h3>{e(p["h1"])}</h3><p>{e(p["description"])}</p><span class="more">Read more →</span></a>'
                    for p in posts)
    main = f"""{page_hero("Oceanus Plumbing Blog", "Expert plumbing tips and local news from Medina’s Oceanus Plumbing & Drain team.", cta=False)}
<section class="block"><div class="wrap"><div class="grid grid-3">{items}</div></div></section>
{schedule_section()}"""
    blog_ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Oceanus Plumbing Blog", "url": DOMAIN + "/blog",
               "blogPost": [{"@type": "BlogPosting", "headline": p["h1"], "url": f"{DOMAIN}/{p['slug']}", "datePublished": p["date"]} for p in posts]}
    simple_page("/blog", "Oceanus Plumbing Blog | Expert Tips & Local News",
                "Plumbing tips, guides and local news from Oceanus Plumbing & Drain in Medina, OH: sewer repair, hydrojetting, water heaters, backflow testing and more.",
                [("Home", "/"), ("Blog", "/blog")], main, ld=[blog_ld], priority="0.7")

LEGAL_TODO = {
    "disclaimer": "Section 3 says the site is “hosted by GroClix, headquartered in Bloomfield, Connecticut.” Update this if hosting changes with the rebuild, and have the legal pages reviewed.",
    "privacy": "This policy mentions comments and user registration, which the site doesn’t have, but doesn’t mention Google Analytics 4 or the photo upload on the service form. Have it reviewed before launch.",
}

def build_legal():
    import glob as _g
    names = {"privacy": "Privacy Policy", "disclaimer": "Disclaimer", "terms-of-use": "Terms of Use",
             "web-accessibility-statement": "Web Accessibility Statement"}
    for slug_, name in names.items():
        d = json.load(open(ROOT / "content" / "legal" / f"{slug_}.json", encoding="utf-8"))
        path = "/" + slug_
        note = todo(LEGAL_TODO[slug_]) if slug_ in LEGAL_TODO else ""
        main = f"""{page_hero(name, f"{BIZ['name']} — {name.lower()}.", eyebrow="Legal", cta=False)}{note}
<section class="block"><div class="wrap prose">{d['body']}</div></section>"""
        desc = d["description"] if 110 <= len(d["description"]) <= 165 else \
            f"Read the {name} for the Oceanus Plumbing & Drain website, serving Medina, OH and Northeast Ohio. Questions? Call 440-841-0021."
        simple_page(path, f"{name} | Oceanus Plumbing & Drain", desc, [("Home", "/"), (name, path)], main, priority="0.2")

def build_404():
    main = f"""{page_hero("Page Not Found", "Sorry — that page doesn’t exist or has moved. Try one of these, or call us 24/7.", eyebrow="404")}
<section class="block"><div class="wrap"><ul class="area-links">
<li><a href="/">Home</a></li><li><a href="/services">All services</a></li><li><a href="/service-areas">Service areas</a></li>
<li><a href="/blog">Blog</a></li><li><a href="/contact">Contact</a></li></ul></div></section>"""
    html_str = head("Page Not Found | Oceanus Plumbing", "Page not found.", "/404", noindex=True) + nav("/404") + f'<main id="main">{main}</main>' + footer()
    (OUT / "404.html").write_text(html_str, encoding="utf-8")

# ---------------------------------------------------------------- /services hub
SERVICE_BLURBS = {  # kept to ~80 characters each so the cards line up
    "/services/sump-pumps": "Repairs, replacements and battery backups that keep your basement dry in heavy rain.",
    "/services/water-heaters": "Tank and tankless water heater repair, replacement and high-efficiency upgrades.",
    "/services/sewer": "Camera inspections, sewer line repair, new line installation and excavation.",
    "/services/drains": "Drain cleaning and high-pressure hydro-jetting for clogs, grease and tree roots.",
    "/services/emergency-plumbing": "Burst pipes, backups and active leaks handled 24/7 across Medina County.",
    "/services/leak-detection-repair": "Hidden leaks found and fixed before they damage floors, walls or ceilings.",
    "/services/backflow-testing": "State-certified backflow testing for commercial facilities and irrigation systems.",
    "/services/water-line-repair": "Leaks, low pressure and damaged supply lines found and fixed for homes and businesses.",
    "/services/commercial-plumbing": "Plumbing and compliance services that keep Medina businesses and facilities running.",
    "/services/faucet-repair": "Dripping, leaking or worn-out faucets repaired, or new fixtures installed.",
    "/services/toilet-repair": "Running, clogged or leaking toilets repaired, plus new toilet installation.",
    "/services/garbage-disposal-repair": "Jammed, leaking or humming garbage disposals repaired or replaced.",
}

def build_services_hub():
    path = "/services"
    title = "Plumbing Services in Medina, OH | Oceanus Plumbing"
    desc = "Every plumbing service from Oceanus in Medina, OH: sump pumps, water heaters, sewer, drains, hydro-jetting, backflow testing and 24/7 emergency plumbing."
    trail = [("Home", "/"), ("Services", path)]
    # 8 headline services; the rest live in the Services dropdown, the hub pages and the link row below.
    top = ["/services/sump-pumps", "/services/water-heaters", "/services/sewer", "/services/drains",
           "/services/emergency-plumbing", "/services/leak-detection-repair", "/services/backflow-testing", "/services/commercial-plumbing"]
    by_url = {s["url"]: s for s in SERVICES}
    cards = [svc_card(by_url[u]["name"], u, SERVICE_BLURBS[u], label="Learn More") for u in top]
    rest = [s for s in SERVICES if s["url"] not in top]
    sub_links = " · ".join(f'<a href="{s["url"]}">{e(s["name"])}</a>' for s in rest)
    item_list = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": s["name"], "url": DOMAIN + s["url"]} for i, s in enumerate(SERVICES)]}
    ld = [ld_business(), ld_breadcrumbs(trail), item_list]
    body = f"""<main id="main">
<section class="hero hero-sm"><div class="wrap"><div>
<span class="eyebrow">Oceanus Plumbing &amp; Drain · Medina, OH</span>
<h1>Plumbing Services in Medina, OH</h1>
<p class="lead">From state-certified backflow testing to hydro-jetting, sewer repair, water heaters and sump pumps — residential and commercial plumbing from a locally owned, 4.9-star team.</p>
<div class="hero-actions">{call_btn()}<a class="btn btn-ghost" href="#schedule">Schedule A Service</a></div>
</div></div></section>
{trust_strip()}
<section class="block"><div class="wrap">
<div class="section-head"><h2>All Services</h2><p>Choose a service to see what’s included, the warning signs to watch for, and answers to common questions.</p></div>
<div class="grid svc-grid svc-grid-4">{''.join(cards)}</div>
<p class="more-svcs dark">Also available: {sub_links}</p>
</div></section>
{gallery_strip(dark=True)}
{reviews_strip()}
{areas_block()}
{schedule_section()}
</main>"""
    write_page(path, head(title, desc, path, ld=ld) + nav(path) + crumbs(trail) + body + footer(), "0.9")

def build_thank_you():
    path = "/thank-you"
    body = f"""<main id="main"><section class="hero hero-sm"><div class="wrap"><div>
<h1>Thank You for Contacting Us</h1>
<p class="lead">We received your request and will get back to you as soon as possible. If you have a plumbing emergency, please call us now.</p>
<div class="hero-actions">{call_btn()}<a class="btn btn-ghost" href="/">Back to home</a></div>
</div></div></section></main>"""
    html_str = head("Thank You | Oceanus Plumbing", "Thanks for contacting Oceanus Plumbing & Drain.", path, noindex=True) + nav(path) + body + footer()
    write_page(path, html_str, sitemap=False)

# ---------------------------------------------------------------- SEO files
def build_seo_files():
    urls = "\n".join(f"  <url><loc>{DOMAIN}{p if p != '/' else '/'}</loc><priority>{pr}</priority></url>" for p, pr in PAGES)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /thank-you\n\nSitemap: {DOMAIN}/sitemap.xml\n")

def build_redirects():
    rows = list(csv.DictReader(open(ROOT / "redirects.csv", encoding="utf-8")))
    # Netlify / Cloudflare Pages format. Spaces in paths must be %-encoded.
    def enc(p): return p.replace(" ", "%20")
    lines = ["# Generated from redirects.csv by build.py — do not edit by hand",
             "# Force HTTPS + www (Netlify: also enable 'Force HTTPS' in domain settings)",
             "http://oceanusohio.com/*      https://www.oceanusohio.com/:splat 301!",
             "http://www.oceanusohio.com/*  https://www.oceanusohio.com/:splat 301!",
             "https://oceanusohio.com/*     https://www.oceanusohio.com/:splat 301!", ""]
    for r in rows:
        lines.append(f"{enc(r['old_url'])}  {r['new_url']}  301")
    (OUT / "_redirects").write_text("\n".join(lines) + "\n")
    # Apache (.htaccess) equivalent
    ht = ["# Generated from redirects.csv by build.py", "ErrorDocument 404 /404.html", "RewriteEngine On",
          "# Force HTTPS and www", "RewriteCond %{HTTPS} off [OR]", "RewriteCond %{HTTP_HOST} !^www\\. [NC]",
          "RewriteRule ^(.*)$ https://www.oceanusohio.com/$1 [L,R=301]", ""]
    import re
    for r in rows:
        old = r["old_url"]
        if old.endswith("/*"):
            pat = "^" + re.escape(old[1:-2]).replace("\\ ", " ") + "/.*$"
        else:
            pat = "^" + re.escape(old[1:]).replace("\\ ", " ") + "/?$"
        pat = pat.replace(" ", "\\s")
        # Case-sensitive on purpose: /service-areas/Medina -> /service-areas/medina would loop with NC.
        ht.append(f'RewriteRule "{pat}" "{r["new_url"]}" [R=301,L]')
    (OUT / ".htaccess").write_text("\n".join(ht) + "\n")
    build_vercel_json(rows)

def build_vercel_json(rows):
    """Vercel ignores _redirects and .htaccess, so write vercel.json (repo root) from redirects.csv.
    Vercel `source` uses path-to-regexp and is case-sensitive by default (so /service-areas/Medina
    -> /service-areas/medina cannot loop). Spaces and '&' are matched raw or %-encoded."""
    def src(p):
        out = ""
        for ch in p:
            if ch == " ": out += "(%20| )"
            elif ch == "&": out += "(&|%26)"
            elif ch in "()[]{}?+:*\\": out += "\\" + ch
            else: out += ch
        return out
    redirects = []
    for r in rows:
        old = r["old_url"]
        source = src(old[:-2]) + "/:path*" if old.endswith("/*") else src(old)
        redirects.append({"source": source, "destination": r["new_url"], "permanent": True})
    cfg = {
        "$schema": "https://openapi.vercel.sh/vercel.json",
        "framework": None,
        "buildCommand": "",
        "installCommand": "",
        "outputDirectory": "public",
        "trailingSlash": False,
        "redirects": redirects,
    }
    (ROOT / "vercel.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    build_home()
    build_services_hub()
    build_sump()
    build_water_heaters()
    build_sewer()
    build_drains()
    build_standalone()
    build_service_areas()
    for c in CITIES:
        build_city(c)
    build_about(); build_team(); build_partners(); build_financing(); build_faqs(); build_contact()
    build_blog(); build_legal(); build_404()
    build_thank_you()
    build_seo_files()
    build_redirects()
    print(f"Built {len(PAGES)} indexable pages + /thank-you into {OUT}")

if __name__ == "__main__":
    main()
