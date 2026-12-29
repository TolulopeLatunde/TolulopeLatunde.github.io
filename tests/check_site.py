from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

class Site(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.links=[]
        self.headings=0
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids, "Duplicate ID"
            self.ids.add(a["id"])
        if tag=="h1":
            self.headings+=1
        if tag=="img":
            assert "alt" in a, "Missing image alt attribute"
        for key in ("href","src"):
            if key in a:
                self.links.append(a[key])

root=Path(__file__).resolve().parents[1]
p=Site()
p.feed((root/"index.html").read_text(encoding="utf-8"))
assert p.headings==1
for link in p.links:
    u=urlsplit(link)
    if u.scheme or u.netloc:
        continue
    if u.path:
        assert (root/unquote(u.path)).is_file(), f"Missing asset: {link}"
    elif u.fragment:
        assert u.fragment in p.ids, f"Missing anchor: {link}"
print("Local assets, anchors, heading and image attributes validated")
