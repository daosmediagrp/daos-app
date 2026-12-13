import pathlib
p = pathlib.Path.home() / "workspace/github-pages-daos-app/facebook-index.html"
s = p.read_text()
old = "'DTEND:20270404T220000Z'"
new = "'DTEND:20270404T230000Z'"
assert s.count(old) == 1, s.count(old)
assert "Get DC7 tickets" in s
s = s.replace(old, new)
p.write_text(s)
print("ok", s.count(new))
