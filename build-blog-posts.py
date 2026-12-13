"""Build the DAOS blog data block for daosmedia.com.

Pulls the latest articles from the Shopify blog (Admin GraphQL via the
Shopify MCP CLI, read-only), sanitizes the body HTML, merges two local
posts (The DAOS Party + I Play Rocky), and injects a `var BLOG_POSTS = [...]`
block into facebook-index.html between the BLOG-POSTS markers.

Run before build-facebook.py. The feed is a build-time embed: it refreshes
only when this script runs and the site is pushed again.
"""
import html
import json
import re
import subprocess
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

BASE = Path(__file__).parent
SHOPIFY = "/opt/hatch/bin/shopify"
MAX_POSTS = 12

QUERY = (
    "query { articles(first: 14, sortKey: PUBLISHED_AT, reverse: true) "
    "{ edges { node { id title handle publishedAt body summary "
    "image { url altText } blog { handle } } } } }"
)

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
            if tag == "a" and name == "href" and re.match(
                r"^(https?://|mailto:|#)", val, re.I
            ):
                keep.append(f'href="{html.escape(val, quote=True)}" target="_blank" rel="noopener"')
            elif tag == "img" and name == "src" and re.match(r"^https?://", val, re.I):
                keep.append(f'src="{html.escape(val, quote=True)}"')
            elif tag == "img" and name == "alt":
                keep.append(f'alt="{html.escape(val, quote=True)}"')
        self.out.append("<" + tag + (" " + " ".join(keep) if keep else "") + ">")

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


def sanitize(body):
    s = Sanitizer()
    s.feed(body or "")
    s.close()
    out = "".join(s.out)
    # Strip the daily machine's backlink footer; the app has its own feed.
    out = re.sub(
        r"<hr>\s*<p>\s*<strong>More from DAOS Magazine:</strong>.*?</p>\s*$",
        "",
        out,
        flags=re.S,
    )
    return out.strip()


def strip_tags(text):
    return html.unescape(re.sub(r"<[^>]+>", " ", text or "")).strip()


def excerpt_for(node):
    text = strip_tags(node.get("summary") or "") or strip_tags(node.get("body") or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text[:180] + ("…" if len(text) > 180 else "")


def fmt_date(iso):
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%B %-d, %Y")
    except Exception:
        return (iso or "")[:10]


def norm(text):
    return re.sub(r"\s+", " ", strip_tags(text)).strip().lower()


def drop_dup_headline(body, title):
    # Drop an <h2> that just repeats the title near the top of the body
    # (the full-post view renders the title as the headline already).
    m = re.search(r"<h2>(.*?)</h2>", body[:400], flags=re.S)
    if m and norm(m.group(1)) == norm(title):
        return (body[:m.start()] + body[m.end():]).strip()
    return body


# Local text fixes applied to pulled Shopify articles (daosmedia.com only —
# the Shopify post itself is unchanged). Bizzy Bee is he/him (Dec 11, 2026).
TEXT_FIXES = {
    "bizzy-bee-went-off-at-the-daos-party-watch-the-full-performance": [
        ("she took the floor", "he took the floor"),
        ("her set was", "his set was"),
        ("Her Top Artists page", "His Top Artists page"),
        ("DAOS CON is the main event, March 7, 2027", "DAOS CON is the main event, April 4, 2027"),
    ],
}

# Local image overrides: daosmedia.com uses a different cover than the
# Shopify article image. Keyed by article handle. Bizzy Bee (Dec 11, 2026):
# reel-frame cover built from the Instagram reel
# https://www.instagram.com/reel/Dg0UzJDoJ0L/ — the Shopify post itself
# keeps its AI cover unless Jake says to match them.
IMAGE_OVERRIDES = {
    "bizzy-bee-went-off-at-the-daos-party-watch-the-full-performance":
        "https://cdn.shopify.com/s/files/1/0596/1901/6866/files/bizzy-bee-daos-party-reel-2026-12-11-1080x1350_82c8dfa3-7bae-43f5-988c-582fb6debf30.webp?v=1797016597",
}

PARTY_POST = {
    "slug": "the-daos-party",
    "title": "The DAOS Party — Saturday, December 5 in Harlem",
    "date": "December 3, 2026",
    "excerpt": (
        "The official pre-party to DAOS CON hits Row House in Harlem this "
        "Saturday, December 5, 5–10 PM. Martial arts, live music, and the "
        "whole DAOS Magazine family under one roof."
    ),
    "image": "https://cdn.shopify.com/s/files/1/0596/1901/6866/files/C4693D6E-AE01-4572-8DC0-736CA5D7FBBD.png?v=1790815495",
    "featured": True,
    "body": (
        "<p><strong>Harlem, stand up.</strong> The DAOS Party — the official "
        "pre-party to DAOS CON — takes over <strong>Row House, 2128 Frederick "
        "Douglass Blvd</strong> this <strong>Saturday, December 5, from 5 to "
        "10 PM</strong>. One night where the fight game, the music, and the "
        "culture all share the same room.</p>"
        "<p>On the mic: <strong>Jake Northfa$e</strong> leads a lineup built "
        "for the stage — Khemali Daniels, Kamaria Sarai, Bizzy Bee, GTS "
        "(Goodtime Slim), KEE.ZEE, Aaron Ross, Gabi The Artist, and CallMe TK "
        "— with <strong>DJ J-Ronin</strong> running the music all night. "
        "Martial artists, recording artists, magazine family, and the "
        "community that built DAOS across 28 editions — everybody eats.</p>"
        "<p>This is the content day that powers the movement: performances, "
        "photos, interviews, and the people behind the pages of DAOS "
        "Magazine, live and in person. If you have ever been featured in the "
        "magazine — or you want to be — you are invited to attend and "
        "represent. Bring your DAOS Card: door check-in runs through the "
        "DAOS App, and every member who checks in earns points toward the "
        "ladder.</p>"
        "<p><strong>Tickets are $20</strong> and moving — grab yours before "
        "Saturday: <a href=\"https://deadlyartofsurvival.com/products/daos-party\">"
        "deadlyartofsurvival.com/products/daos-party</a>. Track the show and "
        "get reminders on Bandsintown: "
        "<a href=\"https://www.bandsintown.com/e/109105174-jake-northfadollare-at-row-house\">"
        "DAOS Party at Row House</a>.</p>"
        "<p>December 5 is the warm-up. DAOS CON is the main event. Be in the "
        "room where it starts — see you in Harlem.</p>"
    ),
}

ROCKY_POST = {
    "slug": "i-play-rocky-the-underdog-story-behind-the-underdog-story",
    "title": "I Play Rocky: The Fight Before the Fight",
    "date": "November 3, 2026",
    "excerpt": (
        "Long before the bell ever rang for Rocky Balboa, Sylvester Stallone "
        "was already in the fight of his life — in a room full of studio "
        "executives who wanted his script and did not want him in it."
    ),
    "image": "",
    "featured": False,
    "body": (
        "<p>Long before the bell ever rang for Rocky Balboa, Sylvester "
        "Stallone was already in the fight of his life — and it was not in a "
        "ring. It was in a room full of studio executives who wanted his "
        "script and did not want him in it.</p>"
        "<p>That is the story Peter Farrelly's <em>I Play Rocky</em> tells. A "
        "broke, unknown actor writes a script about a Philly club fighter, "
        "then refuses a fortune to hand it over unless he gets to play the "
        "lead himself. Anthony Ippolito — who taped his audition in his "
        "grandmother's basement after playing Al Pacino in <em>The Offer</em> "
        "— plays the young Stallone, alongside Stephan James as Carl Weathers "
        "and Matt Dillon as Stallone's father.</p>"
        "<p>The film opens in select theaters November 6 and everywhere "
        "November 20, nearly 50 years after the original <em>Rocky</em> "
        "debuted. And the spirit is already in the gym: RDX's #MyFirstRound "
        "campaign, shared with DAOS by Karen Apablaza of Hudson West PR, is "
        "built around <em>I Play Rocky</em>-inspired gear for your first "
        "round.</p>"
        "<p>Stallone did not win by knocking anybody out in that meeting. He "
        "won by refusing to move. That is the lesson.</p>"
    ),
}


def pull_articles():
    args = json.dumps({"query": QUERY})
    proc = subprocess.run(
        [SHOPIFY, "call-tool", "--name", "graphql_query",
         "--arguments-json", args],
        capture_output=True, text=True, timeout=120,
    )
    if proc.returncode != 0:
        raise SystemExit(f"shopify pull failed: {proc.stderr[:400]}")
    env = json.loads(proc.stdout)
    blob = None
    contents = env.get("content") or env.get("result", {}).get("content", [])
    for c in contents:
        t = c.get("text", "")
        if '"articles"' in t:
            blob = t[t.find("{"):]
            break
    if blob is None:
        raise SystemExit("no articles payload in Shopify response")
    data, _ = json.JSONDecoder().raw_decode(blob)
    return [e["node"] for e in data["data"]["articles"]["edges"]]


def main():
    nodes = pull_articles()[:MAX_POSTS]
    posts = []
    for i, n in enumerate(nodes):
        body = drop_dup_headline(sanitize(n.get("body") or ""), n.get("title") or "")
        excerpt = excerpt_for(n)
        for old, new in TEXT_FIXES.get(n["handle"], []):
            body = body.replace(old, new)
            excerpt = excerpt.replace(old, new)
        posts.append({
            "slug": n["handle"],
            "title": n.get("title") or "",
            "date": fmt_date(n.get("publishedAt") or ""),
            "excerpt": excerpt,
            "image": IMAGE_OVERRIDES.get(n["handle"]) or (n.get("image") or {}).get("url") or "",
            "featured": i == 0,
            "body": body,
        })
    # Featured order: Latin X (first Shopify post), then The DAOS Party,
    # then the rest by date, I Play Rocky last (oldest).
    ordered = [posts[0], PARTY_POST] + posts[1:] + [ROCKY_POST]
    block = (
        "/* BLOG-POSTS-START */\nvar BLOG_POSTS = "
        + json.dumps(ordered, ensure_ascii=False)
        + ";\n/* BLOG-POSTS-END */"
    )
    tpl = (BASE / "facebook-index.html").read_text()
    pattern = re.compile(r"/\* BLOG-POSTS-START \*/.*?/\* BLOG-POSTS-END \*/", re.S)
    tpl, n = pattern.subn(lambda m: block, tpl)
    if n != 1:
        raise SystemExit("BLOG-POSTS markers not found exactly once")
    (BASE / "facebook-index.html").write_text(tpl)
    print(f"injected {len(ordered)} blog posts "
          f"({len(posts)} from Shopify + Party + Rocky)")


if __name__ == "__main__":
    main()
