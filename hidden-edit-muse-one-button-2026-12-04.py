#!/usr/bin/env python3
"""Button/icon cleanup for "Show Muse your card" (Jake, Dec 4, 2026, 8:56 PM):
- Remove the sword icon (&#9876;) next to the button label.
- ONE button only, labeled "Show your Muse card", in the DAOS Card tab
  (renderMuseCardBox). Remove the duplicate button from member card views.
- The #muse route and the aura/sword moment itself are untouched.
Count-checked swaps on facebook-index.html; run after
hidden-edit-muse-sword-polish-2026-12-04.py.
"""
import pathlib, sys

base = pathlib.Path(__file__).parent
path = base / "facebook-index.html"
src = path.read_text()

SWAPS = [
    # 1. Remove the duplicate button from member card views (card render fn).
    (
        "    '<div class=\"cardactions\"><button class=\"btn musebtn\" type=\"button\" style=\"width:100%;padding:14px;font-size:17px\" onclick=\"openMuseMoment(\\'' + escapeHtml(p.id || '') + '\\')\">&#9876; Show Muse your card</button></div>' +\n",
        "",
        1,
    ),
    # 2. DAOS Card tab button (logged in, has card): drop sword icon, relabel.
    (
        "onclick=\"openMuseMoment(\\'' + escapeHtml(myProfile.id) + '\\')\">&#9876; Show Muse your card</button>",
        "onclick=\"openMuseMoment(\\'' + escapeHtml(myProfile.id) + '\\')\">Show your Muse card</button>",
        1,
    ),
    # 3. DAOS Card tab button (logged out, code entry): drop sword icon, relabel.
    (
        "onclick=\"museCodeEntry()\">&#9876; Show Muse your card</button>",
        "onclick=\"museCodeEntry()\">Show your Muse card</button>",
        1,
    ),
    # 4. Box headings match the new button label (3 state variants).
    ("<h3>Show Muse your card</h3>", "<h3>Show your Muse card</h3>", 3),
]

for i, (old, new, expect) in enumerate(SWAPS, 1):
    n = src.count(old)
    if n != expect:
        print(f"SWAP {i}: anchor found {n} times (expected {expect}) — aborting, no write.")
        sys.exit(1)
    src = src.replace(old, new)
    print(f"SWAP {i}: ok")

# Post-conditions: no sword icon anywhere, no old label on buttons/headings.
assert "&#9876;" not in src, "sword icon still present"
assert "Show Muse your card</button>" not in src, "old button label still present"
assert src.count("Show your Muse card</button>") == 2, "expected 2 state-variant buttons (mutually exclusive renders)"

path.write_text(src)
print("wrote", path, len(src), "bytes")
