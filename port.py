#!/usr/bin/env python3
"""One-time porter: turns saved live Duda pages (blog posts + legal pages) into clean content JSON.

Usage: python3 port.py <dir-with-saved-live-html>   -> writes content/blog/*.json and content/legal/*.json

Keeps only semantic HTML (h2-h4, p, ul/ol/li, a, strong/em, br), drops Duda styling, share widgets and
empty paragraphs, and rewrites internal links through redirects.csv so nothing points at an old URL.
The JSON is committed with the site, so the build never depends on the live Duda site.
"""
import csv, html, json, re, sys, urllib.parse
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REDIRECTS = {r["old_url"]: r["new_url"] for r in csv.DictReader(open(ROOT / "redirects.csv", encoding="utf-8"))}
KEEP = {"h1", "h2", "h3", "h4", "p", "ul", "ol", "li", "a", "strong", "b", "em", "i", "br"}
SKIP = {"script", "style", "noscript", "svg", "head", "form", "select", "textarea", "button"}
SHARE = ("whatsapp.com", "mailto:?", "facebook.com/sharer", "twitter.com/intent", "linkedin.com/share", "pinterest.com/pin")
TEL = "tel:+14408410021"


def rewrite(href):
    href = (href or "").strip()
    if href.startswith("tel:"):
        return TEL
    if href.startswith("mailto:"):
        return href
    p = urllib.parse.urlsplit(href)
    if p.netloc and "oceanusohio.com" not in p.netloc:
        return href  # external
    path = urllib.parse.unquote(p.path) or "/"
    frag = "#" + p.fragment if p.fragment else ""
    if path in REDIRECTS:
        return REDIRECTS[path]  # fragments on old service URLs no longer apply
    for old, new in REDIRECTS.items():
        if old.endswith("/*") and path.startswith(old[:-1]):
            return new
    if path.startswith("/service-areas/"):
        path = path.lower()
    if path == "/partners" and p.fragment:
        frag = ""  # Duda anchor ids don't exist on the new page
    return path + frag


class Clean(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.a_stack = [], 0, []

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
            return
        if self.skip or tag not in KEEP:
            return
        if tag == "a":
            href = dict(attrs).get("href", "")
            if any(s in href for s in SHARE) or not href or href.startswith("#"):
                self.a_stack.append(False)
                return
            self.a_stack.append(True)
            ext = urllib.parse.urlsplit(href).netloc and "oceanusohio.com" not in href
            extra = ' rel="noopener" target="_blank"' if ext else ""
            self.out.append(f'<a href="{html.escape(rewrite(href))}"{extra}>')
            return
        tag = {"b": "strong", "i": "em"}.get(tag, tag)
        self.out.append(f"<{tag}>" if tag != "br" else "<br>")

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip or tag not in KEEP or tag == "br":
            return
        if tag == "a":
            if self.a_stack and self.a_stack.pop():
                self.out.append("</a>")
            return
        tag = {"b": "strong", "i": "em"}.get(tag, tag)
        self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(html.escape(data.replace("﻿", "").replace("​", "")))


def tidy(s):
    s = re.sub(r"\s+", " ", s)
    for _ in range(3):
        s = re.sub(r"<(p|li|h[1-4]|strong|em)>\s*(<br>\s*)*</\1>", "", s)
        s = re.sub(r"<(strong|em)>\s*</\1>", " ", s)
    s = re.sub(r"(<br>\s*)+</(p|li|h[2-4])>", r"</\2>", s)
    s = re.sub(r"<p>\s*(<br>\s*)+", "<p>", s)
    s = re.sub(r"</(p|h[2-4]|ul|ol|li)>\s*", r"</\1>\n", s)
    return s.strip()


def clean(raw):
    c = Clean()
    c.feed(raw)
    return tidy("".join(c.out))


def first(s, keys):
    hits = [i for i in (s.find(k) for k in keys) if i >= 0]
    return min(hits) if hits else len(s)


def close_cut(s):
    """Trim anything after the last fully closed block (drops a dangling partial paragraph/heading)."""
    ends = [m.end() for m in re.finditer(r"</(?:p|ul|ol|h2|h3|h4)>", s)]
    s = s[: ends[-1]] if ends else ""
    # the slice may have opened a <ul>/<ol>/<li> before its start; drop stray closers at the top
    s = re.sub(r"^\s*(?:</(?:li|ul|ol)>\s*)+", "", s)
    return s.strip()


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def split_faq(body):
    """Pull a trailing 'Frequently Asked Questions' block into (question, answer) pairs."""
    m = re.search(r"<h[1-3]>\s*Frequently Asked Questions\s*</h[1-3]>", body)
    if not m:
        return body, []
    main, rest = body[: m.start()], body[m.end():]
    faqs = []
    for q, a in re.findall(r"<h[2-4]>(.*?)</h[2-4]>\s*(.*?)(?=<h[2-4]>|$)", rest, re.S):
        ans = text(a)
        if ans and not ans.startswith("Describe the item or answer the question"):  # Duda placeholder
            faqs.append((text(q), " ".join(ans.split())))
    return main, faqs


def meta(raw, name, attr="name"):
    m = re.search(rf'<meta[^>]+{attr}="{name}"[^>]+content="([^"]*)"', raw) or \
        re.search(rf'<meta[^>]+content="([^"]*)"[^>]+{attr}="{name}"', raw)
    return html.unescape(m.group(1)).strip() if m else ""


def port_post(slug_, raw):
    # The live <title> is what Google indexes today; og:title is the longer social-share variant.
    tm = re.search(r"<title>(.*?)</title>", raw, re.S)
    title = (text(tm.group(1)) if tm else "") or meta(raw, "og:title", "property")
    date = re.search(r'"datePublished"\s*:\s*"([^"]+)"', raw)
    body = clean(raw)
    # Body starts after the post's H1 and the "By Oceanus ... • date" byline; ends at the post footer.
    h1 = re.search(r"<h1>.*?</h1>", body)
    if h1:
        body = body[h1.end():]
    stop = first(body, ("&lt; Older Post", "Newer Post &gt;", "Recent Posts"))
    body = body[:stop]
    faq_at = re.search(r"<h[1-3]>\s*Frequently Asked Questions\s*</h[1-3]>", body)
    faq_part = body[faq_at.start():] if faq_at else ""
    main = body[: first(body, ("RESTORE YOUR PEACE",)) if "RESTORE YOUR PEACE" in body else (faq_at.start() if faq_at else len(body))]
    main = re.sub(r"^.*?(?=<p>|<h2>)", "", main, count=1, flags=re.S)  # byline text before first block
    main = re.sub(r"<p>\s*Share this article\s*</p>", "", main)
    main = close_cut(main)
    _, faqs = split_faq(faq_part)
    return {"slug": slug_, "title": title, "h1": text(h1.group(0)) if h1 else title,
            "description": meta(raw, "description"), "date": date.group(1)[:10] if date else "",
            "image": meta(raw, "og:image", "property"), "body": main.strip(), "faqs": faqs}


def port_legal(slug_, raw):
    title = text(re.search(r"<title>(.*?)</title>", raw, re.S).group(1))
    body = clean(raw)
    # Legal pages: content runs from the first numbered/heading block to the footer's "Accepted Payments".
    end = body.find("Accepted Payments")
    body = body[: end if end >= 0 else len(body)]
    start = min([i for i in (body.find(k) for k in ("1. ", "Measures to support", "By using our service")) if i >= 0] or [0])
    start = max(body.rfind("<p>", 0, start), 0) if start else 0
    body = body[start:]
    body = close_cut(body)
    return {"slug": slug_, "title": title, "description": meta(raw, "description"), "body": body}


def main(src):
    src = Path(src)
    out_b, out_l = ROOT / "content" / "blog", ROOT / "content" / "legal"
    out_b.mkdir(parents=True, exist_ok=True)
    out_l.mkdir(parents=True, exist_ok=True)
    for f in sorted((src / "posts").glob("*.html")):
        d = port_post(f.stem, f.read_text(encoding="utf-8", errors="ignore"))
        local = sorted((ROOT / "assets" / "img" / "blog").glob(f"{f.stem}.*"))
        if local:  # keep the already-downloaded copy instead of hotlinking Duda's CDN
            d["image_source"], d["image"] = d["image"], "/" + local[0].relative_to(ROOT).as_posix()
        (out_b / f"{f.stem}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
        print("post ", f.stem, len(d["body"]), "chars,", len(d["faqs"]), "faqs")
    for s in ("privacy", "disclaimer", "terms-of-use", "web-accessibility-statement"):
        d = port_legal(s, (src / f"{s}.html").read_text(encoding="utf-8", errors="ignore"))
        (out_l / f"{s}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
        print("legal", s, len(d["body"]), "chars")


if __name__ == "__main__":
    main(sys.argv[1])
