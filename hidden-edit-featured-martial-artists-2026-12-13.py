from pathlib import Path
p = Path('/home/hatch/workspace/github-pages-daos-app/facebook-index.html')
s = p.read_text()

def rep(old, new, label):
    global s
    n = s.count(old)
    assert n == 1, f'{label}: count {n}'
    s = s.replace(old, new)
    print(label, 'ok')

# 1) Featured section container at top of Martial Artists tab
rep(
    '  <div id="fighterDetail" style="display:none"></div>\n  <div id="fighterList"',
    '  <div id="fighterDetail" style="display:none"></div>\n'
    '  <div class="card"><h3>Featured Martial Artists</h3>'
    '<p class="meta">Every artist DAOS features on the blog is kept here as a featured martial artist.</p>'
    '<div id="featuredMartialArtists" class="fighter-grid"></div></div>\n'
    '  <div id="fighterList"',
    'html-container')

# 2) Featured list + renderer, inserted before loadFighters
featured_js = """/* ---- Featured Martial Artists (Jake, Dec 13, 2026) -------------------
   Every artist we do a blog post for is kept as a featured martial
   artist, in Jake's order: Tony Watts first, then Goodtime Slim,
   RQ Tek, Khaleeq Lewis, Bizzy Bee, then any other blog-post artists
   (appended automatically below from BLOG_POSTS, most recent first).
   This is featured display order only — voting/rankings by votes in
   fighter_profiles and Top Artists are untouched. */
var FEATURED_MARTIAL_ARTISTS = [
  {name: 'Tony Watts', note: 'Grandmaster \\u2014 Head of Security for Teddy Riley, Michael Jackson, Guy, Bon Jovi, DMX, & More', blog: '#blog/gm-tony-watts-head-of-security-for-teddy-riley-michael-jackson-guy-bon-jovi-dmx-more-daos'},
  {name: 'GTS (Goodtime Slim)', note: 'Went off at the DAOS Party \\u2014 watch the performance', blog: 'https://deadlyartofsurvival.com/blogs/news/g-t-s-good-time-slim-went-off-at-the-daos-party-watch-the-performance'},
  {name: 'R.Q. Tek', note: 'Performed live at the DAOS Party \\u2014 watch the performance', blog: 'https://deadlyartofsurvival.com/blogs/news/r-q-tek-went-in-at-the-daos-party-watch-the-performance', voteSlug: 'r-q-tek'},
  {name: 'Khaleeq Lewis', note: 'Knife defense demonstration at the DAOS Party', blog: 'https://deadlyartofsurvival.com/blogs/news/khaleeq-lewis-knife-defense-demonstration-at-the-daos-party'},
  {name: 'Bizzy Bee', note: 'Went off at the DAOS Party \\u2014 watch the full performance', blog: '#blog/bizzy-bee-went-off-at-the-daos-party-watch-the-full-performance', voteSlug: 'bizzy-bee'}
];
function featuredMartialArtists(){
  var list = FEATURED_MARTIAL_ARTISTS.slice();
  var seen = {};
  list.forEach(function(a){ seen[a.name.toLowerCase()] = true; });
  /* Keep future blog-post artists featured too: any BLOG_ARTISTS name
     matching an embedded blog post title/slug, not already listed,
     appends after Jake's five in blog order (most recent first). */
  if (typeof BLOG_POSTS !== 'undefined' && typeof BLOG_ARTISTS !== 'undefined') {
    BLOG_POSTS.forEach(function(post){
      var hay = ((post.title || '') + ' ' + (post.slug || '')).toLowerCase();
      BLOG_ARTISTS.forEach(function(a){
        if (seen[a.name.toLowerCase()]) return;
        for (var j = 0; j < a.match.length; j++) {
          if (hay.indexOf(a.match[j]) !== -1) {
            seen[a.name.toLowerCase()] = true;
            list.push({name: a.name, note: 'Featured on the DAOS blog', blog: '#blog/' + post.slug, voteSlug: artistSlug(a.name)});
            break;
          }
        }
      });
    });
  }
  return list;
}
function renderFeaturedMartialArtists(){
  var box = document.getElementById('featuredMartialArtists');
  if (!box) return;
  box.innerHTML = featuredMartialArtists().map(function(a, i){
    var external = /^https?:\\/\\//.test(a.blog);
    var blogBtn = '<a class="btn" href="' + escapeHtml(a.blog) + '"' + (external ? ' target="_blank" rel="noopener"' : '') + '>Read the feature</a>';
    var voteBtn = a.voteSlug ? '<button class="btn dark" type="button" onclick="openArtist(\\'' + escapeHtml(a.voteSlug) + '\\')">Vote</button>' : '';
    return '<div class="card fighter-card"><div class="fighter-rank">' + (i + 1) + '</div>' +
      fighterPhotoHtml({display_name: a.name}) +
      '<div class="fighter-body"><h3>' + escapeHtml(a.name) + '<span class="catbadge">Featured</span></h3>' +
      '<p class="meta">' + escapeHtml(a.note) + '</p>' + blogBtn + voteBtn + '</div></div>';
  }).join('');
}
async function loadFighters(){"""
rep('async function loadFighters(){', featured_js, 'featured-js')

# 3) Render featured list whenever fighters load (also covers no-Supabase)
rep(
    "  var box = document.getElementById('fighterList'); if (!box) return;\n  if (!supabaseClient) { box.innerHTML = '<p class=\"meta\">Martial artist profiles open soon",
    "  renderFeaturedMartialArtists();\n  var box = document.getElementById('fighterList'); if (!box) return;\n  if (!supabaseClient) { box.innerHTML = '<p class=\"meta\">Martial artist profiles open soon",
    'render-call')

p.write_text(s)
print('written', len(s))
