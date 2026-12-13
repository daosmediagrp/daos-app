import pathlib
p = pathlib.Path.home() / "workspace/github-pages-daos-app/facebook-index.html"
s = p.read_text()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, f"count {c} != {n} for: {old[:120]}"
    s = s.replace(old, new)

party_hero = """<section id="events" class="tabpane">
  <div class="hero"><h1>DAOS <span>PARTY</span></h1><p style="color:#fff;font-weight:bold">Saturday, December 5, 2026 &middot; 5:00 PM &ndash; 10:00 PM<br>Row House, 2128 Frederick Douglass Blvd, Harlem, NYC</p><p id="partyCountdown" style="color:#fff;font-weight:bold;font-size:18px"></p><a class="btn white" href="https://deadlyartofsurvival.com/products/daos-party">Tickets</a><a class="btn dark" href="https://www.bandsintown.com/e/109105174-jake-northfadollare-at-row-house">Bandsintown</a> <button class="btn dark" type="button" onclick="downloadPartyICS()">Add to calendar</button></div>"""

con_hero = """<section id="events" class="tabpane">
  <div class="hero"><h1>DAOS <span>CON 7</span></h1><p style="color:#fff;font-weight:bold">Sunday, March 7, 2027 &middot; Time TBA<br>Row House, 2128 Frederick Douglass Blvd, Harlem, NYC</p><p style="color:#fff">The main event. Martial arts, music and culture &mdash; live, in Harlem. Seminars, special guests, vendors and more.</p><p id="conCountdown" style="color:#fff;font-weight:bold;font-size:18px"></p><a class="btn white" href="https://deadlyartofsurvival.com/products/daos-con-7-tba-payment-also-accepted-at-door">Tickets</a> <button class="btn dark" type="button" onclick="downloadConICS()">Add to calendar</button></div>
  <div class="hero"><h1>DAOS <span>PARTY</span></h1><p style="color:#fff;font-weight:bold">Saturday, December 5, 2026 &middot; 5:00 PM &ndash; 10:00 PM<br>Row House, 2128 Frederick Douglass Blvd, Harlem, NYC</p><p style="color:#fff">The official pre-party to DAOS CON 7 &mdash; Harlem showed up. See you March 7.</p><a class="btn white" href="https://deadlyartofsurvival.com/products/daos-party">Tickets</a><a class="btn dark" href="https://www.bandsintown.com/e/109105174-jake-northfadollare-at-row-house">Bandsintown</a> <button class="btn dark" type="button" onclick="downloadPartyICS()">Add to calendar</button></div>"""

rep(party_hero, con_hero)

rep(
    """<div class="card"><h3>DAOS CON</h3><p>The DAOS Party is the official pre-party to DAOS CON.</p></div>""",
    """<div class="card"><h3>DAOS CON 7 &mdash; Sunday, March 7, 2027</h3><p>Row House, 2128 Frederick Douglass Blvd, Harlem, NYC. The DAOS Party was the official pre-party &mdash; CON 7 is the main event.</p><a class="btn" href="https://deadlyartofsurvival.com/products/daos-con-7-tba-payment-also-accepted-at-door">Get CON 7 tickets</a> <button class="btn dark" type="button" onclick="downloadConICS()">Add to calendar</button></div>""",
)

rep(
    """function updatePartyCountdown(){
  var el=document.getElementById('partyCountdown'); if(!el) return;
  var target=new Date('2026-12-05T17:00:00-05:00').getTime();
  var diff=target-Date.now();
  if(diff<=0){el.textContent='The DAOS Party is on!';return;}""",
    """function updatePartyCountdown(){
  var el=document.getElementById('conCountdown'); if(!el) return;
  var target=new Date('2027-03-07T00:00:00-05:00').getTime();
  var diff=target-Date.now();
  if(diff<=0){el.textContent='DAOS CON 7 is on!';return;}""",
)

rep(
    "  el.textContent=d+' days, '+h+' hours, '+m+' minutes to go';",
    "  el.textContent=d+' days, '+h+' hours, '+m+' minutes to DAOS CON 7';",
)

# add downloadConICS right after downloadPartyICS function
old_ics_end = """  var a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([ics],{type:'text/calendar'})); a.download='daos-party-dec-5-2026.ics'; a.click();
}"""
new_ics = old_ics_end + """
function downloadConICS(){
  var ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//DAOS//DAOS CON 7//EN','BEGIN:VEVENT','UID:daos-con-7-2027@daosmedia.com','DTSTAMP:20261212T000000Z','DTSTART;VALUE=DATE:20270307','DTEND;VALUE=DATE:20270308','SUMMARY:DAOS CON 7','LOCATION:Row House\\\\, 2128 Frederick Douglass Blvd\\\\, Harlem\\\\, NYC','DESCRIPTION:DAOS CON 7 — martial arts, music and culture live in Harlem. Time TBA. Tickets: https://deadlyartofsurvival.com/products/daos-con-7-tba-payment-also-accepted-at-door','END:VEVENT','END:VCALENDAR'].join('\\r\\n');
  var a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([ics],{type:'text/calendar'})); a.download='daos-con-7-mar-7-2027.ics'; a.click();
}"""
rep(old_ics_end, new_ics)

p.write_text(s)
print("OK", len(s))
