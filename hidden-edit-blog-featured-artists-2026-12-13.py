#!/usr/bin/env python3
"""Add Featured Martial Artists strip to top of Blog tab (Jake, Dec 13 2026: "Don't see it in blog").
Count-checked edits to facebook-index.html."""
import pathlib, sys
p = pathlib.Path(__file__).parent / "facebook-index.html"
s = p.read_text()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        sys.exit(f"FAIL count {c} != {n} for: {old[:120]!r}")
    s = s.replace(old, new)
    print(f"ok x{n}: {old[:80]!r}")

# 1. Blog tab: featured container above the feed
rep("""<section id="blog" class="tabpane">
  <div id="blogFeed"></div>""",
"""<section id="blog" class="tabpane">
  <div class="card"><h3>Featured Martial Artists</h3><p class="meta">Every artist DAOS features on the blog is kept here as a featured martial artist.</p><div id="blogFeaturedArtists" class="fighter-grid"></div></div>
  <div id="blogFeed"></div>""")

# 2. renderFeaturedMartialArtists takes a target id (default: Martial Artists tab)
rep("""function renderFeaturedMartialArtists(){
  var box = document.getElementById('featuredMartialArtists');""",
"""function renderFeaturedMartialArtists(boxId){
  var box = document.getElementById(boxId || 'featuredMartialArtists');""")

# 3. Render the strip whenever the blog feed renders (also covers first load:
#    renderBlogFeed() is called at startup, after BLOG_ARTISTS is defined)
rep("""function renderBlogFeed(){
  var feed=document.getElementById('blogFeed');
  if(!feed)return;""",
"""function renderBlogFeed(){
  if(typeof renderFeaturedMartialArtists==='function')renderFeaturedMartialArtists('blogFeaturedArtists');
  var feed=document.getElementById('blogFeed');
  if(!feed)return;""")

p.write_text(s)
print("done", len(s))
