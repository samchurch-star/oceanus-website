# Oceanus rebuild: URL plan & redirect map

Sandbox build. Nothing here touches the live site or domain. Regenerate with `python3 build.py`; preview with `python3 serve.py`.

## URL list

| URL | Type | Status |
|---|---|---|
| / | Home | ✅ built |
| /services | Services hub (all) | ✅ built |
| /services/sump-pumps | Hub | ✅ built |
| /services/sump-pumps/sump-pump-repair | Subpage → /services/sump-pumps | ✅ built |
| /services/sump-pumps/sump-pump-installation | Subpage → /services/sump-pumps | ✅ built |
| /services/water-heaters | Hub | ✅ built |
| /services/water-heaters/water-heater-repair | Subpage → /services/water-heaters | ✅ built |
| /services/water-heaters/water-heater-replacement | Subpage → /services/water-heaters | ✅ built |
| /services/water-heaters/tankless-water-heaters | Subpage → /services/water-heaters | ✅ built |
| /services/sewer | Hub | ✅ built |
| /services/sewer/sewer-line-repair | Subpage → /services/sewer | ✅ built |
| /services/sewer/sewer-line-installation | Subpage → /services/sewer | ✅ built |
| /services/sewer/sewer-excavation | Subpage → /services/sewer | ✅ built |
| /services/drains | Hub | ✅ built |
| /services/drains/drain-cleaning | Subpage → /services/drains | ✅ built |
| /services/drains/hydro-jetting | Subpage → /services/drains | ✅ built |
| /services/emergency-plumbing | Service | ✅ built |
| /services/leak-detection-repair | Service | ✅ built |
| /services/backflow-testing | Service | ✅ built |
| /services/water-line-repair | Service | ✅ built |
| /services/commercial-plumbing | Service | ✅ built |
| /services/faucet-repair | Service | ✅ built |
| /services/toilet-repair | Service | ✅ built |
| /services/garbage-disposal-repair | Service | ✅ built |
| /service-areas | Areas hub | ✅ built |
| /service-areas/medina | Service area | ✅ built |
| /service-areas/brunswick | Service area | ✅ built |
| /service-areas/wadsworth | Service area | ✅ built |
| /service-areas/strongsville | Service area | ✅ built |
| /service-areas/hinckley | Service area | ✅ built |
| /about | About (carried over from live) | ✅ built |
| /team | Team (carried over from live) | ✅ built |
| /partners | Partners (carried over from live) | ✅ built |
| /blog | Blog (carried over from live) | ✅ built |
| /faqs | FAQs (carried over from live) | ✅ built |
| /financing | Financing (carried over from live) | ✅ built |
| /contact | Contact (carried over from live) | ✅ built |
| /privacy | Legal (carried over) | ✅ built |
| /disclaimer | Legal (carried over) | ✅ built |
| /terms-of-use | Legal (carried over) | ✅ built |
| /web-accessibility-statement | Legal (carried over) | ✅ built |
| /200-google-reviews-and-a-4-9-star-rating-thank-you-medina-county | Blog post (slug kept from live) | ✅ built |
| /backflow-testing-in-medina-oh-the-complete-guide-for-businesses-and-homeowners | Blog post (slug kept from live) | ✅ built |
| /how-to-choose-the-best-plumbing-services-in-medina-ohio | Blog post (slug kept from live) | ✅ built |
| /hydrojetting-in-northeast-ohio-the-ultimate-drain-cleaning-fix | Blog post (slug kept from live) | ✅ built |
| /no-hot-water-at-one-sink-common-causes-when-to-call-a-pro | Blog post (slug kept from live) | ✅ built |
| /oceanus-plumbing-drain-november-food-drive-give-a-little-help-a-lot | Blog post (slug kept from live) | ✅ built |
| /riding-the-wave-of-5-star-service-why-northeast-ohio-chooses-oceanus | Blog post (slug kept from live) | ✅ built |
| /safe-and-sustainable-the-advantages-of-eco-friendly-drain-cleaning | Blog post (slug kept from live) | ✅ built |
| /sewer-line-repair-in-medina-oh-warning-signs-camera-inspections-repair-options-costs | Blog post (slug kept from live) | ✅ built |
| /snaking-vs-hydrojetting-why-traditional-snaking-keeps-leaving-northeast-ohio-drains-clogged | Blog post (slug kept from live) | ✅ built |
| /thanksgiving-drain-survival-guide-how-to-keep-grease-peels-guests-from-clogging-your-pipes | Blog post (slug kept from live) | ✅ built |
| /the-heartbeat-of-your-sump-pump-understanding-float-switch-failures | Blog post (slug kept from live) | ✅ built |
| /why-northeast-ohio-rates-oceanus-as-their-top-rated-plumbing-company | Blog post (slug kept from live) | ✅ built |
| /why-professional-drain-cleaning-service-in-ohio-is-essential-for-your-business | Blog post (slug kept from live) | ✅ built |
| /water-heater-repair-upgrades-in-northeast-ohio | Blog post — NOT ported, 301s to /services/water-heaters per brief | redirect |
| /thank-you | Form confirmation (noindex, not in nav or sitemap) | ✅ built |

## Redirect map (all 301)

Source of truth: `redirects.csv`. The build writes `public/_redirects` (Netlify/Cloudflare) and `public/.htaccess` (Apache), both of which also force http→https and non-www→www.

| Old URL | New URL | Note |
|---|---|---|
| `/services4992444e/Sump Pumps` | `/services/sump-pumps` | Old Duda dynamic-page path (still linked from live /services and homepage FAQ) |
| `/services4992444e/Hydro-Jetting & Drain Cleaning` | `/services/drains` | Old Duda dynamic-page path (still linked from live /services and homepage FAQ) |
| `/services4992444e/Sewer Excavation & Repair` | `/services/sewer` | Old Duda dynamic-page path (still linked from live /services and homepage FAQ) |
| `/services4992444e/Water Heater Install/Repair` | `/services/water-heaters` | Old Duda dynamic-page path (still linked from live /services and homepage FAQ) |
| `/services4992444e/Commercial Backflow Testing` | `/services/backflow-testing` | Old Duda dynamic-page path (still linked from live /services and homepage FAQ) |
| `/services4992444e/Water Line Repair` | `/services/water-line-repair` | Old Duda dynamic-page path (still linked from live /services and homepage FAQ) |
| `/services4992444e/Garbage Disposal Repair & Installation` | `/services/garbage-disposal-repair` | Old Duda dynamic-page path (still linked from live /services and homepage FAQ) |
| `/services4992444e/Faucet Repair & Installation` | `/services/faucet-repair` | Old Duda dynamic-page path (still linked from live /services and homepage FAQ) |
| `/services4992444e/Commercial Plumbing` | `/services/commercial-plumbing` | Old Duda dynamic-page path (still linked from live /services and homepage FAQ) |
| `/services/Sump Pumps` | `/services/sump-pumps` | Old service name with spaces |
| `/services/Hydro-Jetting & Drain Cleaning` | `/services/drains` | Old service name with spaces |
| `/services/Sewer Excavation & Repair` | `/services/sewer` | Old service name with spaces |
| `/services/Water Heater Install/Repair` | `/services/water-heaters` | Old service name with spaces |
| `/services/Commercial Backflow Testing` | `/services/backflow-testing` | Old service name with spaces |
| `/services/Water Line Repair` | `/services/water-line-repair` | Old service name with spaces |
| `/services/Garbage Disposal Repair & Installation` | `/services/garbage-disposal-repair` | Old service name with spaces |
| `/services/Faucet Repair & Installation` | `/services/faucet-repair` | Old service name with spaces |
| `/services/Commercial Plumbing` | `/services/commercial-plumbing` | Old service name with spaces |
| `/services/sump-pump-repair` | `/services/sump-pumps/sump-pump-repair` | Live URL in current sitemap; single intent -> matching subpage |
| `/services/water-heater-repair` | `/services/water-heaters/water-heater-repair` | Live URL in current sitemap; slug intent = repair |
| `/services/sewer-repair` | `/services/sewer/sewer-line-repair` | Live URL in current sitemap; slug intent = repair |
| `/services/hydrojetting-drain-cleaning` | `/services/drains` | Live URL in current sitemap; covers both drain cleaning + hydro-jetting -> hub |
| `/sump-pump-installation-medina-ohio` | `/services/sump-pumps/sump-pump-installation` | Legacy URL (404 on live today) |
| `/water-heater-installationrepair-medina-ohio` | `/services/water-heaters` | Legacy URL; install+repair combined -> hub |
| `/water-heater-repair-upgrades-in-northeast-ohio` | `/services/water-heaters` | CHECK: this is a LIVE blog post (Oct 9 2026) in the current sitemap; redirecting removes it |
| `/sewer-excavation-repair-medina-ohio` | `/services/sewer` | Legacy URL; excavation+repair combined -> hub |
| `/hydro-jettingdrain-cleaning-medina-ohio` | `/services/drains` | Legacy URL; hydro-jetting+drain cleaning combined -> hub |
| `/service-areas/Medina` | `/service-areas/medina` | Live URL in current sitemap; lowercase |
| `/service-areas/Brunswick` | `/service-areas/brunswick` | Live URL in current sitemap; lowercase |
| `/service-areas/Wadsworth` | `/service-areas/wadsworth` | Live URL in current sitemap; lowercase |
| `/service-areas/Strongsville` | `/service-areas/strongsville` | Live URL in current sitemap; lowercase |
| `/service-areas/Hinckley` | `/service-areas/hinckley` | Live URL in current sitemap; lowercase |
| `/services4992444e` | `/services` | Old Duda collection root |
| `/services4992444e/*` | `/services` | Catch-all for any other old Duda dynamic service page (must stay last) |

## Open TODOs (not invented, need your input)

- **Form backend**: `FORM_ENDPOINT` in `assets/js/site.js` is empty, so the sandbox form redirects to /thank-you without sending anything. Tell me where submissions should go (Netlify Forms, Formspree, the CRM, etc.).
- **aggregateRating schema**: needs the exact rating and review count from Google Business Profile. The site only says "4.9 stars, 200+".
- **Team**: Sam added per owner. Still confirm "John" vs "Jon" spelling.
- **Review count**: the live homepage and About meta still say "110+" in places. I used 200+ everywhere.
- **Blog redirect**: `/water-heater-repair-upgrades-in-northeast-ohio` is a *live blog post*. It's redirected because the brief asked for it. Confirm, or drop the row to keep the post.
- **Hosting**: which host? That decides whether `_redirects` or `.htaccess` gets used.
- **Hero image** is 1.6 MB PNG. Convert to WebP before launch.

- **Coupon terms** (/financing): the live site gives no expiry dates or exclusions. Also confirm the 4 offers are current. On the live page the $85 and $100 coupon descriptions are swapped; they're corrected here.
- **Legal pages**: ported word for word. The Disclaimer names GroClix (Bloomfield, CT) as host. The Privacy Policy mentions comments and registration, which the site doesn't have, but doesn't mention GA4 or photo uploads. Have both reviewed.
- **Emergency / leak detection / toilet pages**: owner details needed. See the yellow TODO box on each page.
- **City pages**: real local details needed for each town. Wadsworth, Strongsville and Hinckley have no sourced local facts.
- **Blog post titles** are kept from the live `<title>` tags. The reviews post is titled "Top-Rated Plumber in Medina, OH | 200 Google Reviews", which competes with /service-areas/medina. Consider retitling it.

## Maintenance

- `python3 build.py`: rebuild `public/`.
- `python3 check.py`: SEO, tracking and link checks. Exits non-zero on any problem.
- `python3 serve.py`: local preview with redirects, clean URLs and the 404 page.
- `python3 port.py <dir>`: one-time import of saved live Duda pages into `content/`. Already done; the JSON files in `content/` are the source of truth now.

## Visual style (restyled to match the live site)

- Brand art comes from the live site, saved in `assets/img/brand/`: tentacle, wave dividers, ocean waves, trident and seahorse line art, the "Monster Leaks?" pipe, and the hero video poster. Service-card photos are in `assets/img/svc/`.
- **Accepted Payments** now shows the same six icons as the live footer: Mastercard, Visa, American Express, Discover, Cash and Check. They're in `assets/img/pay/`.
- **Hero video** (`assets/video/hero.mp4`) is the live clip, 25.7 MB. It only loads on screens 768px and wider; phones see the poster image instead. TODO: compress it to about 3–5 MB before launch (ffmpeg isn't installed on this machine).
- Payment icon alt text on the live site is wrong (e.g. the check icon reads "White blank square"). The rebuild uses correct labels.

## Motion and interaction (added after review)

- **Corners:** buttons and containers all use one 15px radius (`--r` in site.css).
- **First-visit intro:** water fills the screen and the logo shows, then the water drains away. It plays once per browser (`localStorage` key `oc_intro`) and is skipped for reduced-motion users. A timer in the page `<head>` always clears it, so it never depends on site.js loading.
- **Tentacle:** the live art is used twice, cut into a pipe layer and an arms layer. The arms burst out of the pipe hole as the section scrolls in, then sway with scroll speed and position.
- **Service-area map:** the Leaflet library is saved in `assets/vendor/leaflet` and only loads when the map nears view. Each town has a pin, and hovering a town link lights up its pin (and the reverse). Pins open a popup with the city page link and a call link. The map is on the homepage, every service page, the /service-areas hub and each city page.
- **TODO (launch):** the map uses OpenStreetMap's public tiles, which is fine for the sandbox. For production, switch to a tile provider with an API key (e.g. MapTiler or Stadia), per OSM's tile usage policy.

## Media, reviews and interaction (round 4)
- **Real photos everywhere:** 39 live-site images in `assets/img/media/`, covering crew on site, the vans and job work. Interior pages now use a live-style photo header picked by URL (`HERO_IMG` in build.py). Service, city, about, team, contact and hub pages also get an "Oceanus On the Job" gallery (`GALLERY`).
- **Breadcrumbs** now sit inside every interior hero. `hero_postprocess()` moves them there; the BreadcrumbList JSON-LD is unchanged.
- **Trust bar:** one row on a floating navy card that overlaps the hero wave. Every item links somewhere (coupons, Google reviews, hydro-jetting, financing, backflow, tel). On phones it scrolls sideways.
- **Reviews carousel:** two auto-scrolling rows built from `content/reviews.json`. That file holds all 75 five-star text reviews the live Elfsight widget showed on 2026-12-09 (69 Google, 4 Thumbtack, 2 Facebook). Review text is verbatim. Names are shortened to first name + last initial because one reviewer's display name contains their email address. The carousel pauses on hover, and long reviews expand on hover. TODO: refresh the file before launch, or replace it with a live feed. Avatars are hot-linked from Google; consider self-hosting them.
- **Coupons:** the cards use the live icons (`content/coupon-icons.json`). Clicking a card opens a lightbox with Download (PNG), Send to someone (Web Share), Email it and Copy link. The graphics are generated at `/assets/img/coupons/*.svg`. They carry **no terms**, because the live site lists none; see the TODO on /financing.
- **Wisetack band:** restored to the live look (ocean-texture navy, ice check circles, blob photo, blue "Pay over time" card with the white Wisetack logo, full disclosure text).
- **About mascot:** rides in from the right when scrolled into view, inside a blob mask; the drop-shadow is gone.
- **4K / 1440p screens:** a head script sets `html { zoom: innerWidth / 1920 }` above 1920px, so large monitors show 1080p proportions. Verified at 3840×2160: no horizontal overflow and map pins still clickable.

## Round 6: cards, partners, town photos
- Every service card (home, /services, service hubs, city pages) now uses a real job photo from `assets/img/cards/` (720px thumbs cut from the live-site media).
- Town photos: Medina, Brunswick and Strongsville come from the live site. Wadsworth (public domain, Turner00) and Hinckley (CC BY-SA 4.0, Icebob99) come from Wikimedia Commons and are credited under the town cards. **TODO (owner):** replace those two with Oceanus's own photos if available, then remove the credit line.
- Partners page uses the live copy verbatim plus each partner's own logo; the accent colours are matched to each logo. **TODO (owner):** confirm each partner is happy with how their logo and colours are shown.
- Service card blurbs were shortened to about 80 characters so the cards line up. They summarise the existing service-page content and add no new claims.
- **TODO (owner):** Add the Oceanus Thumbtack profile URL. The review sections show the Thumbtack rating with an icon, but it isn't linked because no Oceanus profile URL could be confirmed.
