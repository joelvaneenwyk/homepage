"""Verify Hugo output offline or build and check both publishing targets."""

import argparse
import base64
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import xml.etree.ElementTree as ET
from functools import cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from urllib.robotparser import RobotFileParser


PRODUCTION_URL = "https://joelvaneenwyk.com/"
PAGES_URL = "https://joelvaneenwyk.github.io/homepage/"


@cache
def integrity(path):
    digest = hashlib.sha512(path.read_bytes()).digest()
    return "sha512-" + base64.b64encode(digest).decode("ascii")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.assets = []
        self.social = {}
        self.links = []
        self.menu = []
        self.images = []
        self.in_recent = False
        self.recent_links = []
        self.recent_dates = []

    def handle_endtag(self, tag):
        if tag == "ul":
            self.in_recent = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        rel = (attrs.get("rel") or "").lower().split()
        if tag == "ul" and "recent-posts" in (attrs.get("class") or "").split():
            self.in_recent = True
        if self.in_recent and tag == "time" and attrs.get("datetime"):
            self.recent_dates.append(attrs["datetime"])
        if tag == "a" and attrs.get("href"):
            if self.in_recent:
                self.recent_links.append(attrs["href"])
            self.links.append(attrs["href"])
            if "menu-item" in (attrs.get("class") or "").split():
                self.menu.append(attrs["href"])
        if tag == "img":
            self.images.extend(attrs[key] for key in ("src", "data-src") if key in attrs)
        if "data-svg-src" in attrs:
            self.images.append(attrs["data-svg-src"])
        if tag == "link" and {"icon", "apple-touch-icon", "mask-icon"}.intersection(rel):
            self.images.append(attrs.get("href"))
        if tag == "meta":
            self.social[attrs.get("property") or attrs.get("name")] = attrs.get("content")
        if tag == "link" and "canonical" in rel:
            self.canonicals.append(attrs.get("href"))
        if tag == "script" and "src" in attrs:
            self.assets.append((attrs["src"], attrs.get("integrity")))
        if tag == "link" and ("stylesheet" in rel or attrs.get("as") in ("style", "script")):
            self.assets.append((attrs.get("href"), attrs.get("integrity")))


def check_incident(root, base, urls, search):
    route = "when-www-stopped-working/"
    url = base + route
    entry = next((row for row in search if urljoin(base, row["uri"]) == url), None)
    if url not in urls or not entry:
        raise ValueError("Incident missing from sitemap or search")

    home = Page()
    home.feed((root / "index.html").read_text(encoding="utf-8"))
    home.close()
    links = [urljoin(base, href) for href in home.recent_links]
    dates = home.recent_dates
    if len(links) != 3 or len(set(links)) != 3 or not set(links) <= urls:
        raise ValueError("Expected three distinct recent links on Home pointing to published pages")
    if len(dates) != 3 or dates != sorted(dates, reverse=True):
        raise ValueError("Expected three dates in descending order on Home")
    # Allow the report to roll off the list as newer work is published.
    if url not in links and dates[-1] < entry["date"]:
        raise ValueError("Incident missing from Recent posts")
    if url in links and dates[links.index(url)] != entry["date"]:
        raise ValueError("Incorrect date for the incident on Home")

    document = (root / route / "index.html").read_text(encoding="utf-8")
    # The site-wide copyright holder also uses class="author".
    if "post-meta" in document or "post-author" in document:
        raise ValueError("Incident shows a blog byline")
    metadata = re.findall(r'<script type="application/ld\+json">(.*?)</script>', document, re.S)
    if not metadata:
        raise ValueError("Missing incident metadata")
    for block in metadata:
        data = json.loads(block)
        if data.get("@type") != "WebPage" or "author" in data or data.get("url") != url:
            raise ValueError("Incorrect incident metadata")

    def links_to_incident(path):
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        page.close()
        location = urljoin(base, path.relative_to(root).as_posix())
        return any(urljoin(location, href) == url for href in page.links)

    if not links_to_incident(root / "categories/documentation/index.html"):
        raise ValueError("Incident missing from Docs")
    for section in ("posts", "categories/news"):
        directory = root / section
        for path in [directory / "index.html", *directory.glob("page/*/index.html")]:
            if path.is_file() and links_to_incident(path):
                raise ValueError(f"Incident listed as a post in {path}")
    for path in root.rglob("index.xml"):
        if any(item.findtext("link") == url for item in ET.parse(path).findall("channel/item")):
            raise ValueError(f"Incident listed in post feed {path}")


def check_robots(root, base):
    rules = RobotFileParser()
    rules.parse((root / "robots.txt").read_text(encoding="utf-8").splitlines())
    if rules.site_maps() != [urljoin(base, "sitemap.xml")]:
        raise ValueError("Missing or incorrect sitemap in robots.txt")
    if not rules.can_fetch("*", base):
        raise ValueError(f"Homepage blocked by robots.txt: {base}")
    for directory in ("tmp/", "thirdparty/", "data/"):
        if rules.can_fetch("*", urljoin(base, directory)):
            raise ValueError(f"Missing restriction for {directory} in robots.txt")
    for agent in ("MJ12bot", "AhrefsBot", "ZoominfoBot"):
        if rules.can_fetch(agent, base):
            raise ValueError(f"Missing restriction for {agent} in robots.txt")


def check_theme_css(root):
    # Sass can emit removed color functions verbatim. Browsers drop those declarations.
    for path in (root / "css").glob("style.*.css"):
        css = path.read_text(encoding="utf-8")
        # Ignore comments and quoted content, including examples of Sass syntax.
        css = re.sub(r"""/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""", "", css, flags=re.S)
        match = re.search(r"(?<![\w-])(?:darken|lighten|opacify)\(|:\s*\$[\w-]+\s*[;}]", css)
        if match:
            raise ValueError(f"Uncompiled Sass in {path}: {match.group()}")


def check(root, base):
    def local(url):
        if not url or not url.startswith(base):
            raise ValueError(f"Expected a URL under {base}, got {url!r}")
        path = (root / unquote(urlsplit(url[len(base):]).path)).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f"Path outside build directory: {url}")
        return path / "index.html" if path.is_dir() else path

    # Let Hugo resolve draft URLs using the same permalink rules as the build.
    drafts = subprocess.check_output(
        ["hugo", "list", "drafts"], text=True, encoding="utf-8",
        env={**os.environ, "HUGO_BASEURL": base},
    )
    for row in csv.DictReader(io.StringIO(drafts)):
        if local(row["permalink"]).is_file():
            raise ValueError(f"Draft published: {row['path']}")

    # Azure caches every CSS and JS URL for a year. Check even unlinked files.
    for path in root.rglob("*"):
        if path.suffix.lower() in (".css", ".js") and path.is_file():
            digest = hashlib.sha512(path.read_bytes()).hexdigest()
            if not path.stem.endswith("." + digest):
                raise ValueError(f"Immutable asset lacks its content fingerprint: {path}")

    canonical = {}
    assets = set()
    contact_pages = {root / "index.html", root / "contact/index.html"}
    recipients = set()
    for path in root.rglob("*.html"):
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        page.close()
        canonical[path] = page.canonicals
        if path in contact_pages:
            # Keep public inquiries independent of domain forwarding until verified (#198).
            links = [unquote(link) for link in page.links if link.lower().startswith("mailto:")]
            if len(links) != 1 or not re.fullmatch(r"mailto:[a-z0-9.+_-]+@gmail\.com", links[0], re.I):
                raise ValueError(f"Expected one direct Gmail contact link in {path}")
            recipients.add(links[0])
        if path in (root / "index.html", root / "about/index.html"):
            if [page.social.get("og:url")] != page.canonicals:
                raise ValueError(f"Incorrect canonical or social URL in {path}")
            for name in ("og:image", "twitter:image"):
                if not local(page.social.get(name)).is_file():
                    raise ValueError(f"Missing {name} in {path}")
        location = urljoin(base, path.relative_to(root).as_posix())
        resources = page.images.copy()
        if path == root / "index.html":
            if not page.menu:
                raise ValueError("Homepage navigation is empty")
            resources.extend(page.menu)
        for src in resources:
            if not src:
                raise ValueError(f"Empty image or menu URL in {path}")
            url = urljoin(location, src)
            parsed = urlsplit(url)
            if parsed.scheme not in ("http", "https") or parsed.netloc != urlsplit(base).netloc:
                continue
            if not local(url).is_file():
                raise ValueError(f"Missing image or menu target in {path}: {src}")
        for src, expected in page.assets:
            if not src:
                raise ValueError(f"Missing asset URL in {path}")
            url = urljoin(location, src)
            host = (urlsplit(url).hostname or "").rstrip(".")
            if host == "polyfill.io" or host.endswith(".polyfill.io"):
                raise ValueError(f"Obsolete Polyfill.io dependency in {path}")
            if urlsplit(url).netloc != urlsplit(base).netloc:
                continue
            asset = local(url)
            if integrity(asset) != expected:
                raise ValueError(f"Missing or incorrect integrity in {path} for {src}")
            assets.add(asset)

    if not contact_pages.issubset(canonical) or len(recipients) != 1:
        raise ValueError("Home and Contact must both link to the same mailbox")

    search = json.loads((root / "index.json").read_text(encoding="utf-8"))
    if not search:
        raise ValueError("Empty search index")
    for manifest in ("site.webmanifest", "manifest.json"):
        for icon in json.loads((root / manifest).read_text(encoding="utf-8"))["icons"]:
            if not local(urljoin(base, icon["src"])).is_file():
                raise ValueError(f"Missing icon in {manifest}: {icon['src']}")

    sitemap = ET.parse(root / "sitemap.xml")
    urls = {loc.text for loc in sitemap.findall(".//{*}loc")}
    check_incident(root, base, urls, search)
    if base not in urls:
        raise ValueError(f"Homepage missing from sitemap: {base}")
    for url in urls:
        if canonical.get(local(url)) != [url]:
            raise ValueError(f"Missing page or wrong canonical: {url}")

    check_robots(root, base)
    check_theme_css(root)

    feed = ET.parse(root / "index.xml")
    items = feed.findall("channel/item")
    if feed.findtext("channel/link") != base or not items:
        raise ValueError("Missing RSS items or incorrect RSS site URL")
    for item in items:
        for field in ("link", "guid"):
            if not local(item.findtext(field)).is_file():
                raise ValueError(f"Broken RSS {field} for {item.findtext('title')}")

    print(f"{base} — {len(urls)} sitemap pages, {len(items)} RSS entries, "
          f"{len(assets)} local scripts and styles verified")


def build_and_check(pages_url):
    os.chdir(Path(__file__).resolve().parents[1])
    for directory, base in (("dist/www", PRODUCTION_URL), ("dist/pages", pages_url)):
        command = ["hugo", "--cleanDestinationDir", "--destination", directory]
        # Let Hugo read the production URL from config so an incorrect value fails validation.
        if directory == "dist/pages":
            command.extend(["--baseURL", base])
        subprocess.run(command, check=True)
        check(Path(directory).resolve(), base)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="build and verify both sites")
    parser.add_argument("--pages-url", help="override the mirror URL for --build")
    parser.add_argument("site_dir", nargs="?", type=Path)
    parser.add_argument("base_url", nargs="?")
    args = parser.parse_args()
    if args.build and args.site_dir is not None:
        parser.error("--build cannot be combined with a site directory or base URL")
    if args.pages_url is not None and not args.build:
        parser.error("--pages-url requires --build")
    try:
        if args.build:
            build_and_check((args.pages_url or PAGES_URL).rstrip("/") + "/")
        else:
            directory = args.site_dir or Path("dist/www")
            check(directory.resolve(), (args.base_url or PRODUCTION_URL).rstrip("/") + "/")
    except (ValueError, OSError, ET.ParseError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"Site validation failed: {exc}")
