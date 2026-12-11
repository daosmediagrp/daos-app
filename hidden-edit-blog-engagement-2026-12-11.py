"""Add Like / Vote / Comment engagement to blog posts (Dec 11, 2026).

Edits facebook-index.html:
- Adds BLOG_ARTISTS map + blogPostArtist() (title/slug match, then body
  fallback only when exactly one artist is named), blog like helpers
  (localStorage), blog comment helpers (localStorage), and rewrites
  openBlogPost() to render Like / Vote / Comment / Share buttons under
  every post. Vote reuses the existing Top Artists vote page
  (#/artist/<slug>); posts with no single artist send Vote to #rankings.
- Does NOT touch BLOG_POSTS data or run build-blog-posts.py (no re-pull).
Run, then run build-facebook.py to regenerate index.html.
"""
import re
from pathlib import Path

BASE = Path(__file__).parent
SRC = BASE / "facebook-index.html"
tpl = SRC.read_text()

ENGAGEMENT_JS = r'''/* Blog engagement (Dec 11, 2026): Like / Vote / Comment on blog posts.
   Likes and comments are stored per browser (localStorage) — no
   blog_comments table exists in Supabase yet. Vote reuses the existing
   Top Artists vote page (#/artist/<slug>); posts with no single artist
   send Vote to the Top Artists leaderboard (#rankings). */
var BLOG_ARTISTS = [
  {name:'Bizzy Bee', match:['bizzy bee']},
  {name:'GTS (Goodtime Slim)', match:['good time slim','goodtime slim','g.t.s.']},
  {name:'Jake Northfa$e', match:['jake northfa']},
  {name:'Frank Knight', match:['frank knight']},
  {name:'Khemali Daniels', match:['khemali daniels']},
  {name:'Kamaria Sarai', match:['kamaria sarai']},
  {name:'KEE.ZEE', match:['kee.zee','keezee']},
  {name:'Aaron Ross', match:['aaron ross']},
  {name:'Gabi The Artist', match:['gabi the artist']},
  {name:'CallMe TK', match:['callme tk']},
  {name:'Only Stori', match:['only stori']},
  {name:'Duce Da Privilege', match:['duce da privilege']},
  {name:'Mandella Eskia', match:['mandella eskia']},
  {name:'EMANGETALIFE', match:['emangetalife']},
  {name:'Tenacious DEI', match:['tenacious dei']},
  {name:'R.Q. Tek', match:['r.q. tek','rq tek']}
];
function blogArtistMatches(hay){
  var found=[];
  for(var i=0;i<BLOG_ARTISTS.length;i++){
    var a=BLOG_ARTISTS[i];
    for(var j=0;j<a.match.length;j++){
      if(hay.indexOf(a.match[j])!==-1){ found.push(a); break; }
    }
  }
  return found;
}
function blogPostArtist(p){
  var m=blogArtistMatches((p.title+' '+p.slug).toLowerCase());
  if(m.length===1) return {name:m[0].name, slug:artistSlug(m[0].name)};
  if(m.length>1) return null;
  var bodyText=(p.body||'').replace(/<[^>]+>/g,' ').toLowerCase();
  var bm=blogArtistMatches(bodyText);
  if(bm.length===1) return {name:bm[0].name, slug:artistSlug(bm[0].name)};
  return null;
}
function blogLikeKey(slug){ return 'daos-blog-like-'+slug; }
function blogLikeCountKey(slug){ return 'daos-blog-likecount-'+slug; }
function blogLikeCount(slug){
  var n=0; try{ n=parseInt(localStorage.getItem(blogLikeCountKey(slug))||'0',10)||0; }catch(e){}
  return n;
}
function blogLikeLabel(slug){
  var liked=false; try{ liked=localStorage.getItem(blogLikeKey(slug))==='1'; }catch(e){}
  var n=blogLikeCount(slug);
  return (liked?'Liked &#10003;':'Like') + (n?' ('+n+')':'');
}
function toggleBlogLike(slug,btn){
  var liked=false, n=blogLikeCount(slug);
  try{
    liked=localStorage.getItem(blogLikeKey(slug))==='1';
    if(liked){ localStorage.removeItem(blogLikeKey(slug)); n=Math.max(0,n-1); }
    else { localStorage.setItem(blogLikeKey(slug),'1'); n=n+1; }
    localStorage.setItem(blogLikeCountKey(slug), String(n));
  }catch(e){}
  if(btn) btn.innerHTML=blogLikeLabel(slug);
}
function blogCommentsKey(slug){ return 'daos-blog-comments-'+slug; }
function getBlogComments(slug){
  try{ return JSON.parse(localStorage.getItem(blogCommentsKey(slug))||'[]')||[]; }catch(e){ return []; }
}
function renderBlogComments(slug){
  var box=document.getElementById('blogComments-'+slug);
  if(!box) return;
  var list=getBlogComments(slug);
  box.innerHTML = list.length ? list.map(function(c){
    return '<div class="comment"><div class="comment-body"><b>'+escapeHtml(c.n||'DAOS fan')+'</b><p>'+escapeHtml(c.t)+'</p></div></div>';
  }).join('') : '<p class="meta">Be the first to comment.</p>';
}
function toggleBlogComments(slug,btn){
  var wrap=document.getElementById('blogCommentsWrap-'+slug);
  if(!wrap) return;
  var show=wrap.style.display==='none';
  wrap.style.display=show?'block':'none';
  if(show){ renderBlogComments(slug); }
}
function submitBlogComment(slug){
  var nEl=document.getElementById('blogCommentName-'+slug);
  var tEl=document.getElementById('blogCommentText-'+slug);
  if(!tEl) return;
  var t=tEl.value.trim(); if(!t) return;
  var list=getBlogComments(slug);
  list.push({n:(nEl?nEl.value.trim():''), t:t, d:Date.now()});
  try{ localStorage.setItem(blogCommentsKey(slug), JSON.stringify(list)); }catch(e){}
  if(nEl) nEl.value=''; tEl.value='';
  renderBlogComments(slug);
  var btn=document.querySelector('[data-blog-comment-btn="'+slug+'"]');
  if(btn) btn.textContent='Comment ('+list.length+')';
}
'''

OLD_OPEN = """function openBlogPost(slug){
  var p=blogPostBySlug(slug);
  var feed=document.getElementById('blogFeed');
  var post=document.getElementById('blogPost');
  if(!post)return;
  if(!p){showBlogFeed();return;}
  if(feed)feed.style.display='none';
  var bfCard=document.getElementById('blogFormCard'); if(bfCard)bfCard.style.display='none';
  post.style.display='block';
  var cover=p.image?'<img class="blogcover" src="'+escapeHtml(p.image)+'" alt="">':'';
  post.innerHTML='<div class="card">'
    +'<span class="blogback" onclick="location.hash=\\'#blog\\'">&larr; All stories</span>'
    +cover
    +'<h2>'+escapeHtml(p.title)+'</h2>'
    +'<p class="meta">DAOS Magazine &middot; '+escapeHtml(p.date)+'</p>'
    +'<div class="blogbody">'+p.body+'</div>'
    +'<button class="btn dark" onclick="sharePost(\\''+p.slug+'\\',this)">&#128279; Share</button>'
    +'</div>';
  window.scrollTo(0,0);
}"""

NEW_OPEN = """function openBlogPost(slug){
  var p=blogPostBySlug(slug);
  var feed=document.getElementById('blogFeed');
  var post=document.getElementById('blogPost');
  if(!post)return;
  if(!p){showBlogFeed();return;}
  if(feed)feed.style.display='none';
  var bfCard=document.getElementById('blogFormCard'); if(bfCard)bfCard.style.display='none';
  post.style.display='block';
  var cover=p.image?'<img class="blogcover" src="'+escapeHtml(p.image)+'" alt="">':'';
  var artist=blogPostArtist(p);
  var cc=getBlogComments(p.slug).length;
  var voteBtn=artist
    ? '<button class="btn" type="button" onclick="location.hash=\\'#/artist/'+artist.slug+'\\'">Vote for '+escapeHtml(artist.name)+'</button>'
    : '<button class="btn" type="button" onclick="location.hash=\\'#rankings\\'">Vote for an artist</button>';
  post.innerHTML='<div class="card">'
    +'<span class="blogback" onclick="location.hash=\\'#blog\\'">&larr; All stories</span>'
    +cover
    +'<h2>'+escapeHtml(p.title)+'</h2>'
    +'<p class="meta">DAOS Magazine &middot; '+escapeHtml(p.date)+'</p>'
    +'<div class="blogbody">'+p.body+'</div>'
    +'<div style="display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 6px">'
    +'<button class="btn" type="button" onclick="toggleBlogLike(\\''+p.slug+'\\',this)">'+blogLikeLabel(p.slug)+'</button>'
    +voteBtn
    +'<button class="btn dark" type="button" data-blog-comment-btn="'+p.slug+'" onclick="toggleBlogComments(\\''+p.slug+'\\',this)">Comment'+(cc?' ('+cc+')':'')+'</button>'
    +'<button class="btn dark" onclick="sharePost(\\''+p.slug+'\\',this)">&#128279; Share</button>'
    +'</div>'
    +'<div id="blogCommentsWrap-'+p.slug+'" style="display:none">'
    +'<div id="blogComments-'+p.slug+'"></div>'
    +'<div class="comment-form"><input id="blogCommentName-'+p.slug+'" placeholder="Your name" maxlength="40"><input id="blogCommentText-'+p.slug+'" placeholder="Add a comment..." maxlength="500"></div>'
    +'<button class="btn" type="button" style="margin-top:8px" onclick="submitBlogComment(\\''+p.slug+'\\')">Post comment</button>'
    +'</div>'
    +'</div>';
  renderBlogComments(p.slug);
  window.scrollTo(0,0);
}"""

if ENGAGEMENT_JS.strip() in tpl:
    print("engagement JS already present — skipping insert")
else:
    anchor = "function openBlogPost(slug){"
    assert tpl.count(anchor) == 1, f"openBlogPost anchor count {tpl.count(anchor)}"
    tpl = tpl.replace(anchor, ENGAGEMENT_JS + anchor, 1)
    print("inserted engagement JS before openBlogPost")

assert OLD_OPEN in tpl, "old openBlogPost body not found"
tpl = tpl.replace(OLD_OPEN, NEW_OPEN, 1)
print("rewrote openBlogPost with Like/Vote/Comment buttons")
SRC.write_text(tpl)
print("wrote", SRC, SRC.stat().st_size, "bytes")
