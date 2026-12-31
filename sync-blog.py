#!/usr/bin/env python3
"""Sync DAOS blog posts from Shopify's public Atom feed into the app.

Stdlib only — runs in GitHub Actions hourly (see
.github/workflows/sync-blog.yml). Pulls the latest 12 articles from
https://deadlyartofsurvival.com/blogs/news.atom, gets each cover image
from the article page's og:image, preserves existing featured posts and
the local I Play Rocky post, and injects the BLOG_POSTS block into both
index.html and facebook-index.html between the BLOG-POSTS markers.
Exits 0 with no file changes when nothing is new.
"""
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

BASE = Path(__file__).parent
FEED_URL = "https://deadlyartofsurvival.com/blogs/news.atom"
MAX_POSTS = 12
LOCAL_SLUGS = {"i-play-rocky-the-underdog-story-behind-the-underdog-story"}
FILES = ["index.html", "facebook-index.html"]
UA = {"User-Agent": "DAOS-App-Blog-Sync/1.0 (+https://daosmedia.com)"}
NS = {"a": "http://www.w3.org/2005/Atom"}

ALLOWED_TAGS = {
    "p", "br", "h2", "h3", "h4", "strong", "b", "em", "i", "u", "a", "img",
    "ul", "ol", "li", "blockquote", "div", "span", "figure", "figcaption",
    "hr", "table", "thead", "tbody", "tr", "td", "th",
}
DROP_CONTENT_TAGS = {
    "script", "style", "iframe", "object", "embed", "form", "button",
    "textarea", "select", "title", "noscript", "svg", "video", "audio",
    "canvas", "template",
}
VOID_TAGS = {"br", "hr", "img"}


class Sanitizer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.drop_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in DROP_CONTENT_TAGS:
            self.drop_depth += 1
            return
        if self.drop_depth or tag not in ALLOWED_TAGS:
            return
        keep = []
        for name, val in attrs:
            val = val or ""
            if name.startswith("on") or name == "style":
                continue
            if tag == "a" and name == "href" and re.match(r"^(https?://|mailto:|#)", val, re.I):
                keep.append(f' href="{html.escape(val, quote=True)}" target="_blank" rel="noopener"')
            elif tag == "img" and name == "src" and re.match(r"^https?://", val, re.I):
                keep.append(f' src="{html.escape(val, quote=True)}"')
            elif tag == "img" and name == "alt":
                keep.append(f' alt="{html.escape(val, quote=True)}"')
        self.out.append(f"<{tag}{''.join(keep)}>")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in DROP_CONTENT_TAGS:
            if self.drop_depth:
                self.drop_depth -= 1
            return
        if self.drop_depth or tag not in ALLOWED_TAGS or tag in VOID_TAGS:
            return
        self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.drop_depth:
            self.out.append(html.escape(data))


def sanitize(body_html):
    s = Sanitizer()
    s.feed(body_html or "")
    s.close()
    return "".join(s.out).strip()


def strip_tags(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def og_image(article_url):
    try:
        page = fetch(article_url).decode("utf-8", "ignore")
    except Exception as e:
        print(f"warn: og:image fetch failed for {article_url}: {e}", file=sys.stderr)
        return ""
    for pat in (
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
    ):
        m = re.search(pat, page, re.I)
        if m:
            return html.unescape(m.group(1))
    return ""


def existing_posts():
    text = (BASE / "index.html").read_text(encoding="utf-8")
    m = re.search(r"var BLOG_POSTS = (\[.*?\]);\s*/\* BLOG-POSTS-END", text, re.S)
    if not m:
        return []
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError:
        return []


def feed_posts():
    root = ET.fromstring(fetch(FEED_URL))
    posts = []
    for entry in root.findall("a:entry", NS)[:MAX_POSTS]:
        link = ""
        for lnk in entry.findall("a:link", NS):
            if lnk.get("rel") in (None, "alternate"):
                link = lnk.get("href", "")
                break
        slug = link.rstrip("/").rsplit("/", 1)[-1] if link else ""
        if not slug:
            continue
        published = entry.findtext("a:published", default="", namespaces=NS)
        try:
            date = datetime.fromisoformat(published).strftime("%B %-d, %Y")
        except ValueError:
            date = published[:10]
        summary = strip_tags(entry.findtext("a:summary", default="", namespaces=NS))
        summary = re.sub(r"\s*More$", "", summary).strip()
        if len(summary) > 220:
            summary = summary[:217].rsplit(" ", 1)[0] + "…"
        body = sanitize(entry.findtext("a:content", default="", namespaces=NS))
        posts.append({
            "slug": slug,
            "title": (entry.findtext("a:title", default="", namespaces=NS) or "").strip(),
            "date": date,
            "excerpt": summary,
            "image": og_image(link) if link else "",
            "featured": False,
            "body": body,
        })
    return posts


def main():
    fresh = feed_posts()
    if not fresh:
        print("error: no posts parsed from feed; leaving files unchanged", file=sys.stderr)
        return 1
    preserved = [p for p in existing_posts()
                 if p.get("featured") or p.get("slug") in LOCAL_SLUGS]
    seen, merged = set(), []
    for p in preserved + fresh:
        if p["slug"] in seen:
            continue
        seen.add(p["slug"])
        merged.append(p)
    block = "/* BLOG-POSTS-START */\nvar BLOG_POSTS = " + \
        json.dumps(merged, ensure_ascii=False) + ";\n/* BLOG-POSTS-END */"
    pattern = re.compile(r"/\* BLOG-POSTS-START \*/.*?/\* BLOG-POSTS-END \*/", re.S)
    changed = []
    for name in FILES:
        path = BASE / name
        text = path.read_text(encoding="utf-8")
        if not pattern.search(text):
            print(f"error: BLOG-POSTS markers not found in {name}", file=sys.stderr)
            return 1
        new = pattern.sub(lambda _: block, text, count=1)
        if new != text:
            path.write_text(new, encoding="utf-8")
            changed.append(name)
    print(f"{len(merged)} posts ({len(preserved)} preserved, {len(fresh)} from feed); "
          f"changed: {', '.join(changed) if changed else 'none'}")
    if merged:
        print("newest:", merged[len(preserved)]["title"] if len(merged) > len(preserved) else merged[0]["title"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
