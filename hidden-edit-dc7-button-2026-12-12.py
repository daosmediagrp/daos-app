import pathlib
p = pathlib.Path(__file__).parent / "facebook-index.html"
s = p.read_text()
old = "Get CON 7 tickets"
new = "Get DC7 tickets"
count = s.count(old)
assert count == 1, f"expected exactly 1 occurrence, found {count}"
s = s.replace(old, new)
assert s.count(new) == 1
assert s.count(old) == 0
p.write_text(s)
print(f"replaced {count} occurrence: {old!r} -> {new!r}")
