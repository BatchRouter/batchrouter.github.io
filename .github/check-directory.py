"""Validate the public catalog without requests to live product sites."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
HOME = "https://batchrouter.github.io/"


class Directory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.canonicals = []
        self.products = []
        self.packages = {}
        self.in_packages = False
        self.structured = False
        self.heading = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "h3":
            self.heading = True
        if tag == "script":
            self.structured = values.get("type") == "application/ld+json"
        if tag == "link" and values.get("rel") == "canonical":
            self.canonicals.append(values["href"])
        if tag == "details" and values.get("class") == "packages":
            self.in_packages = True
            self.packages[self.products[-1]] = set()
        if tag == "a" and self.in_packages:
            self.packages[self.products[-1]].add(values["href"])
        if tag == "a" and self.heading:
            self.products.append(urljoin(HOME, values["href"]))
        for key in ("src", "href"):
            if key in values:
                self.links.add(values[key])

    def handle_endtag(self, tag):
        if tag == "details":
            self.in_packages = False
        if tag == "script":
            self.structured = False
        if tag == "h3":
            self.heading = False

    def handle_data(self, data):
        if self.structured:
            self.graph = json.loads(data)["@graph"]


def check():
    page = Directory()
    page.feed((ROOT / "index.html").read_text(encoding="utf-8"))
    page.close()
    assert page.canonicals == [HOME], "Check the homepage canonical URL"
    # Every app brings its own installer. DiskWiz has none before 0.2.1.
    releases = "https://github.com/BatchRouter/"
    previews = {"ShellWiz": "v0.1.17", "FileWiz": "v0.2.0", "KeyWiz": "v0.2.0"}
    expected = {f"{releases}{name}/releases/download/{tag}/{name}-Setup.ewz" for name, tag in previews.items()}
    expected |= {f"{releases}{name}/releases/latest/download/{name}-Setup.ewz" for name in (
        "StartWiz", "StoreWiz", "ApiWiz", "BenchWiz", "CopyWiz", "DesignWiz", "GrepWiz", "HashWiz",
        "McpWiz", "SearchWiz", "SortWiz", "SpaceWiz", "TaskWiz", "TermWiz", "WatchWiz", "ZipWiz")}
    actual = {link for link in page.links if link.endswith(".ewz")}
    assert actual == expected, f"Check installer links: {actual ^ expected}"
    for link in page.links:
        if link.startswith("./"):
            target = (ROOT / link).resolve()
            assert target.is_relative_to(ROOT) and target.is_file(), link
    catalog, = (item["mainEntity"] for item in page.graph if item["@type"] == "CollectionPage")
    entries = catalog["itemListElement"]
    assert entries and len(entries) == catalog["numberOfItems"]
    assert [item["position"] for item in entries] == list(range(1, len(entries) + 1))
    assert [item["url"] for item in entries] == page.products, "Catalog and JSON-LD differ"
    for entry in entries:
        slug = entry["name"]
        # A release and its manifest must belong to this card, including previews.
        base = f"{releases}{slug}/releases/"
        release = base + ("tag/" + previews[slug] if slug in previews else "latest")
        download = release.replace("/tag/", "/download/") if slug in previews else release + "/download"
        manifest = "SHA256SUMS.txt" if slug == "SpaceWiz" else "SHA256SUMS"
        packages = page.packages[entry["url"]]
        assert release in packages and f"{download}/{manifest}" in packages, slug
        native = packages - {release, f"{download}/{manifest}"}
        assert all(link.startswith(download + "/") and not link.endswith(".ewz") for link in native), slug
        if slug not in {"DiskWiz", "ExeWiz", "DocWiz", "DesignWiz", "CoreWiz"}:
            assert native, f"Missing native packages for {slug}"
        assert entry["url"] == f"{HOME}{slug}/"
        guide = f"/DocWiz/{slug.lower()}/"
        # DocWiz 0.2.2 brings these manuals. Link them when it is published.
        waiting = slug in {"SortWiz", "StoreWiz", "TaskWiz", "TermWiz"}
        assert (guide in page.links) != waiting, f"Check the guide link for {slug}"
    urls = {HOME, *page.products}
    assert len(urls) == len(entries) + 1, "Duplicate product URL"
    sitemap = ElementTree.parse(ROOT / "sitemap.xml")
    locations = [loc.text for loc in sitemap.findall(".//{*}loc")]
    assert len(locations) == len(urls) and set(locations) == urls, "Check sitemap.xml"
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8").splitlines()
    listed = {line.split(":", 1)[1].strip() for line in robots if line.startswith("Sitemap:")}
    assert listed == {url + "sitemap.xml" for url in urls}, "Check robots.txt"
    print(f"Verified {len(entries)} directory entries, local assets and sitemap links")


if __name__ == "__main__":
    check()
