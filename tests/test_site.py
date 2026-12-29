"""Checks the static landing page in site/. Standard library only."""
import json
import re
import struct
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

import pytest

SITE = Path(__file__).resolve().parents[1] / "site"
BASE = "https://bananatruck.github.io/FableFrog/"
PAGES = {"index.html": BASE, "privacy/index.html": BASE + "privacy/"}


class Page(HTMLParser):
    """Collects the tags of one page, plus the text of its title and scripts."""

    def __init__(self, path):
        super().__init__()
        self.tags, self.text, self.open, self.footer_links = [], {}, [], []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag in ("title", "script", "footer"):
            self.open.append(attrs.get("type", tag) if tag == "script" else tag)
        if tag == "a" and "footer" in self.open:
            self.footer_links.append(attrs.get("href"))

    def handle_endtag(self, tag):
        if tag in ("title", "script", "footer") and self.open:
            self.open.pop()

    def handle_data(self, data):
        if self.open:
            self.text[self.open[-1]] = self.text.get(self.open[-1], "") + data

    def find(self, tag, **wanted):
        return [a for t, a in self.tags if t == tag and all(a.get(k) == v for k, v in wanted.items())]

    def meta(self, key):
        found = self.find("meta", name=key) or self.find("meta", property=key)
        return found[0]["content"] if found else None


def loads(page):
    """Every address the browser fetches by itself when it opens the page."""
    for tag, attrs in page.tags:
        if tag == "link" and attrs.get("rel") != "canonical":
            yield attrs["href"]
        if tag != "a":
            for key in ("src", "srcset", "poster", "data"):
                if key in attrs:
                    yield attrs[key]


@pytest.fixture(params=PAGES)
def page(request):
    path = SITE / request.param
    found = Page(path)
    found.path, found.url = path, PAGES[request.param]
    return found


def test_the_page_says_what_it_is(page):
    assert page.find("html", lang="en")
    assert len(page.find("h1")) == 1
    assert 10 < len(page.text["title"].strip()) <= 70
    assert 50 < len(page.meta("description")) <= 170
    assert page.find("link", rel="canonical")[0]["href"] == page.url


def test_nothing_is_loaded_from_elsewhere(page):
    for address in loads(page):
        assert "//" not in address, address
        assert (page.path.parent / address).is_file(), address


def test_links_on_the_site_lead_somewhere(page):
    ids = {a["id"] for _, a in page.tags if "id" in a}
    for link in page.find("a"):
        href = link["href"]
        if href.startswith("#"):
            assert href[1:] in ids, href
        elif "//" not in href:
            target = page.path.parent / href
            assert target.is_file() or (target / "index.html").is_file(), href


def test_the_styles_load_only_local_files():
    css = (SITE / "style.css").read_text()
    assert "@import" not in css
    for address in re.findall(r"url\(['\"]?([^'\")]+)", css):
        assert (SITE / address).is_file(), address


def test_nothing_is_stored_or_sent(page):
    script = page.text.get("script", "")
    for banned in ("cookie", "localStorage", "sessionStorage", "indexedDB", "fetch(",
                   "XMLHttpRequest", "sendBeacon", "WebSocket"):
        assert banned not in script
    assert not page.find("form")


def test_the_footer_links_to_the_privacy_page():
    assert "privacy/" in Page(SITE / "index.html").footer_links


def test_the_share_picture_is_1200_by_630():
    page = Page(SITE / "index.html")
    assert page.meta("og:image") == page.meta("twitter:image") == BASE + "og.png"
    assert page.meta("og:title") and page.meta("og:description") and page.meta("og:image:alt")
    assert page.meta("twitter:card") == "summary_large_image"
    head = (SITE / "og.png").read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", head[16:24]) == (1200, 630)


def test_the_structured_data_is_valid_and_claims_no_rating():
    data = json.loads(Page(SITE / "index.html").text["application/ld+json"])
    assert data["@type"] == "SoftwareApplication" and data["url"] == BASE
    assert "aggregateRating" not in data and "review" not in data


def test_the_sitemap_lists_both_pages():
    found = [e.text for e in ET.parse(SITE / "sitemap.xml").iter() if e.tag.endswith("loc")]
    assert sorted(found) == sorted(PAGES.values())


def test_the_limits_are_said_plainly():
    text = " ".join((SITE / "index.html").read_text().split())
    assert "A grown-up should stay" in text
    assert "not a filter" in text
    assert "has not been tested with children" in text
    assert not re.search(r"child[- ]safe|\bfree\b|\bsafe\b", text, re.I)
