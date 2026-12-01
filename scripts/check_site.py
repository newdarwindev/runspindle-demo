#!/usr/bin/env python3
"""Validate public demo routes, anchors, assets, and evidence labels."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ROUTES = ("index.html", "business.html", "drill-down.html")
RELEASE = "releases/tag/demo-193b07c4eae8"
RUN = "actions/runs/46617642839"


class Page(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.source = (ROOT / name).read_text()
        self.ids = set()
        self.refs = []
        self.labels = []
        self.h1 = 0
        self.feed(self.source)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if "id" in a:
            assert a["id"] not in self.ids, a["id"]
            self.ids.add(a["id"])
        if "aria-labelledby" in a:
            self.labels += a["aria-labelledby"].split()
        if tag == "img":
            assert a.get("alt") or a.get("src") == "assets/keep-your-workflow-vision.svg", a
        self.refs.extend(a[key] for key in ("src", "href") if key in a)


pages = {route: Page(route) for route in ROUTES}
for route, page in pages.items():
    assert page.h1 == 1 and set(page.labels) <= page.ids, route
    assert RELEASE in page.source and RUN in page.source, route
    assert "public release upload</a> was denied" in page.source, route
    assert "44769346897" not in page.source, route
    for ref in page.refs:
        u = urlsplit(ref)
        if u.netloc:
            assert u.scheme == "https" and u.hostname in {
                "github.com", "newdarwindev.github.io"
            }, ref
            continue
        path = u.path or route
        assert not path.startswith("/") and ".." not in Path(path).parts, ref
        assert (ROOT / path).is_file(), (route, ref)
        if u.fragment:
            assert path in pages and u.fragment in pages[path].ids, (route, ref)
assert "If the result cannot be verified, report Unknown and do not repeat the write." in pages["index.html"].source
assert "Keep the AI workflow you already run." in pages["business.html"].source
print("PASS: 3 public pages, local targets and assets, durable reel, publisher denial, and uncertain-write wording.")
