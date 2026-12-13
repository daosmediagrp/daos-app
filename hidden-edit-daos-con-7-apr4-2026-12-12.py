import pathlib
p = pathlib.Path.home() / "workspace/github-pages-daos-app/facebook-index.html"
s = p.read_text()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, f"count {c} != {n} for: {old[:140]}"
    s = s.replace(old, new)

rep(
 '<div class="hero"><h1>DAOS <span>CON 7</span></h1><p style="color:#fff;font-weight:bold">Sunday, March 7, 2027 &middot; Time TBA<br>Row House, 2128 Frederick Douglass Blvd, Harlem, NYC</p><p style="color:#fff">The main event. Martial arts, music and culture &mdash; live, in Harlem. Seminars, special guests, vendors and more.</p>',
 '<div class="hero"><h1>DAOS <span>CON 7</span></h1><p style="color:#fff;font-weight:bold">Sunday, April 4, 2027 &middot; 1:00 PM<br>551 Grand Street, Manhattan, NY</p><p style="color:#fff">The main event. Martial arts, music and culture &mdash; live in Manhattan. Seminars, special guests, vendors and more.</p>')

rep(
 '<div class="hero"><h1>DAOS <span>PARTY</span></h1><p style="color:#fff;font-weight:bold">Saturday, December 5, 2026 &middot; 5:00 PM &ndash; 10:00 PM<br>Row House, 2128 Frederick Douglass Blvd, Harlem, NYC</p><p style="color:#fff">The official pre-party to DAOS CON 7 &mdash; Harlem showed up. See you March 7.</p>',
 '<div class="hero"><h1>DAOS <span>PARTY</span></h1><p style="color:#fff;font-weight:bold">Next date: TBA</p><p style="color:#fff">Last party: Saturday, December 5, 2026 at Row House, Harlem &mdash; the official pre-party to DAOS CON 7. Harlem showed up. Next date to be announced.</p>')

rep(
 '<div class="card"><h3>DAOS CON 7 &mdash; Sunday, March 7, 2027</h3><p>Row House, 2128 Frederick Douglass Blvd, Harlem, NYC. The DAOS Party was the official pre-party &mdash; CON 7 is the main event.</p>',
 '<div class="card"><h3>DAOS CON 7 &mdash; Sunday, April 4, 2027, 1:00 PM</h3><p>551 Grand Street, Manhattan, NY. The DAOS Party was the official pre-party &mdash; CON 7 is the main event.</p>')

rep("var target=new Date('2027-03-07T00:00:00-05:00').getTime();",
    "var target=new Date('2027-04-04T13:00:00-04:00').getTime();")

rep("'DTSTART;VALUE=DATE:20270307','DTEND;VALUE=DATE:20270308'",
    "'DTSTART:20270404T170000Z','DTEND:20270404T220000Z'")
rep("'LOCATION:Row House\\\\, 2128 Frederick Douglass Blvd\\\\, Harlem\\\\, NYC','DESCRIPTION:DAOS CON 7 — martial arts, music and culture live in Harlem. Time TBA.",
    "'LOCATION:551 Grand Street\\\\, Manhattan\\\\, NY','DESCRIPTION:DAOS CON 7 — martial arts, music and culture live in Manhattan. Doors 1:00 PM.")
rep("a.download='daos-con-7-mar-7-2027.ics'", "a.download='daos-con-7-apr-4-2027.ics'")

rep("{event: 'daos-con-7-2027-03-07', name: 'DAOS CON 7', detail: 'Mar 7, 2027 · New York City'}",
    "{event: 'daos-con-7-2027-03-07', name: 'DAOS CON 7', detail: 'Apr 4, 2027 · Manhattan, NY'}")
rep("if (slug === 'daos-con-7') return 'DAOS CON 7 — Mar 7';",
    "if (slug === 'daos-con-7') return 'DAOS CON 7 — Apr 4';")
rep('<option value="daos-con-7">DAOS CON 7 — Mar 7</option>',
    '<option value="daos-con-7">DAOS CON 7 — Apr 4</option>')

p.write_text(s)
print("OK", len(s))
