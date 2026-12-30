"""Check the BatchRouter homepage and its local dependencies offline."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
HOME = "https://batchrouter.github.io/"
CARDS = {
    "BatchRouter": "https://batchrouter.com/",
    "Wiz tools": HOME + "StartWiz/",
}


class Page(HTMLParser):
    def __init__(self, filename):
        super().__init__()
        self.links = []
        self.canonicals = []
        self.assets = set()
        self.headings = []
        self.structured_data = []
        self.site_names = []
        self.in_json = False
        self.in_heading = False
        self.feed((ROOT / filename).read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "a":
            self.links.append(values["href"])
            self.headings.append("")
        elif tag == "h2":
            self.in_heading = True
        elif tag == "link" and values.get("rel") == "canonical":
            self.canonicals.append(values["href"])
        elif tag in ("image", "link"):
            self.assets.add(values["href"])
        elif tag == "meta" and values.get("property") == "og:image":
            self.assets.add(values["content"])
        elif tag == "meta" and values.get("property") == "og:site_name":
            self.site_names.append(values["content"])
        elif tag == "script" and values.get("type") == "application/ld+json":
            self.in_json = True
        if "src" in values:
            self.assets.add(values["src"])

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_json = False
        if tag in ("a", "h2"):
            self.in_heading = False

    def handle_data(self, data):
        if self.in_json:
            self.structured_data.append(json.loads(data))
        if self.in_heading and self.headings:
            self.headings[-1] += data


def check_assets(references):
    pending = {urljoin(HOME, reference) for reference in references}
    checked = set()
    while pending:
        url = pending.pop()
        checked.add(url)
        assert url.startswith(HOME), f"Expected a local asset: {url}"
        path = (ROOT / urlsplit(url).path.lstrip("/")).resolve()
        assert path.is_relative_to(ROOT) and path.is_file(), f"Missing asset: {url}"
        if path.suffix == ".css":
            for value in re.findall(r"url\(([^)]+)\)", path.read_text(encoding="utf-8")):
                dependency = urljoin(url, value.strip(" '\""))
                if dependency not in checked:
                    pending.add(dependency)


def check_search_files():
    sitemap = ElementTree.parse(ROOT / "sitemap.xml")
    namespace = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locations = [loc.text for loc in sitemap.findall("s:url/s:loc", namespace)]
    assert locations == [HOME], "The root sitemap should list only the homepage"

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8").splitlines()
    assert "User-agent: *" in robots and "Allow: /" in robots, "Check crawler access"
    listed = [line.partition(":")[2].strip() for line in robots if line.startswith("Sitemap:")]
    for url in (HOME, CARDS["Wiz tools"], HOME + "NoteWiz/", HOME + "ContextWiz/", HOME + "MailWiz/"):
        assert url + "sitemap.xml" in listed, f"Missing sitemap for {url}"
    assert len(set(listed)) == len(listed), "Duplicate sitemap in robots.txt"
    for url in listed:
        assert url.startswith(HOME) and url.endswith("/sitemap.xml"), f"Invalid sitemap: {url}"

    key = "3d72d861cd90f692338201cfc950705d"
    assert (ROOT / f"{key}.txt").read_text(encoding="utf-8").strip() == key, "Check the IndexNow key"


def check():
    home = Page("index.html")
    assert home.canonicals == [HOME], "Check the homepage canonical URL"
    assert home.site_names == ["BatchRouter"], "Check the Open Graph site name"
    websites = [item for item in home.structured_data if item.get("@type") == "WebSite"]
    assert len(websites) == 1, "Expected one WebSite entity on the homepage"
    site = websites[0]
    assert site.get("@context") == "https://schema.org", "Check the WebSite context"
    assert site.get("name") == home.site_names[0], "Site names must agree"
    assert site.get("url") == home.canonicals[0], "Use the homepage canonical for WebSite"
    assert len(home.links) == len(CARDS), "Expected two homepage cards"
    assert dict(zip(home.headings, home.links)) == CARDS, "Check card titles and destinations"
    missing = Page("404.html")
    assert missing.links == ["/"], "The error page should link back to the homepage"
    check_assets(home.assets | missing.assets)
    check_search_files()
    print("Verified both homepage cards, 404 link, local assets, sitemaps and IndexNow key")


if __name__ == "__main__":
    check()
