#!/usr/bin/env python3
"""Dec 13, 2026 Jake fixes:
1. Remove Featured Martial Artists card from Blog tab (keep it in Martial Artists tab).
2. Fix Blog shifting to Music: tab indices were off by one (Blog is tab 5,
   Music is tab 6, but blogBtn/openBlogForm used [6] = Music, so opening
   Blog highlighted Music). Fix indices AND make showTab derive the active
   button from the tab id so a wrong index can never shift the highlight.
"""
import pathlib, sys
p = pathlib.Path(__file__).parent / "facebook-index.html"
s = p.read_text()
orig = s

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f"FAIL count {n} != {count} for: {old[:120]!r}")
        sys.exit(1)
    s = s.replace(old, new)
    print(f"ok x{count}: {old[:90]!r}")

# 1. Remove featured card from Blog section only (fighters tab card uses
#    id="featuredMartialArtists", blog one id="blogFeaturedArtists")
rep('  <div class="card"><h3>Featured Martial Artists</h3><p class="meta">Every artist DAOS features on the blog is kept here as a featured martial artist.</p><div id="blogFeaturedArtists" class="fighter-grid"></div></div>\n  <div id="blogFeed"></div>',
    '  <div id="blogFeed"></div>')
rep("  if(typeof renderFeaturedMartialArtists==='function')renderFeaturedMartialArtists('blogFeaturedArtists');\n", "")

# 2a. Fix wrong tab indices (Blog=5, Music=6, Fighters=8, Network=9, Rankings=10, Shop=12)
rep("var blogBtn=document.querySelectorAll('#tabs button')[6];",
    "var blogBtn=document.querySelectorAll('#tabs button')[5];")
rep("showTab('blog', tabs[6]);", "showTab('blog', tabs[5]);")
rep("showTab('music', tabs[7]);", "showTab('music', tabs[6]);")
rep("var fightersBtn = document.querySelectorAll('#tabs button')[9];",
    "var fightersBtn = document.querySelectorAll('#tabs button')[8];")
rep("showTab('network', document.querySelectorAll('#tabs button')[10]);",
    "showTab('network', document.querySelectorAll('#tabs button')[9]);", count=2)
# escaped goTab indices inside generated HTML strings
rep(r"goTab(\'fighters\',9)", r"goTab(\'fighters\',8)")
rep(r"goTab(\'rankings\',11)", r"goTab(\'rankings\',10)")
rep(r"goTab(\'network\',10)", r"goTab(\'network\',9)")
rep(r"goTab(\'shop\',13)", r"goTab(\'shop\',12)")
rep("goTab('bookacall',13)", "goTab('bookacall',-1)")

# 2b. Harden showTab: derive active button from id, ignore mismatched btn
rep("""function showTab(id,btn){
  document.querySelectorAll('.tabpane').forEach(function(s){s.classList.toggle('active',s.id===id)});
  document.querySelectorAll('#tabs button').forEach(function(b){b.classList.toggle('active',b===btn)});""",
"""function showTab(id,btn){
  document.querySelectorAll('.tabpane').forEach(function(s){s.classList.toggle('active',s.id===id)});
  /* Active tab button is derived from the tab id (Dec 13, 2026 fix):
     callers passing a stale button index (Blog passed Music's) made the
     tab bar shift to the wrong tab. The id is the source of truth. */
  var _tabBtns=document.querySelectorAll('#tabs button'), _match=null;
  _tabBtns.forEach(function(b){ if((b.getAttribute('onclick')||'').indexOf("showTab('"+id+"'")===0) _match=b; });
  if(_match) btn=_match;
  _tabBtns.forEach(function(b){b.classList.toggle('active',b===btn)});""")

assert 'blogFeaturedArtists' not in s, "blog featured still present"
assert s.count('id="featuredMartialArtists"') == 1, "fighters featured card must remain"
assert s != orig
p.write_text(s)
print("wrote", p, len(s), "bytes; delta", len(s)-len(orig))
