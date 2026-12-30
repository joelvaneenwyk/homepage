"""Exercise both Hugo outputs offline after scripts/check-site.py --build.

Install playwright==1.62.0 in a virtual environment, then run
python scripts/check-browser.py with Chrome or Chromium on PATH.
"""

import os
import re
import shutil
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import expect, sync_playwright


def serve_build(route, root, base):
    """Map only this target's URLs to its built files, including on the mirror."""
    url = route.request.url
    if not url.startswith(base):
        route.abort()
        return
    path = root / unquote(urlsplit(url[len(base):]).path)
    if path.is_dir():
        path /= "index.html"
    path = path.resolve()
    if not path.is_relative_to(root) or not path.is_file():
        route.fulfill(status=404, body="Missing build output")
        return
    route.fulfill(path=path)


def check_site(browser, directory, base):
    print(f"Testing {directory} at {base}", flush=True)
    root = Path(directory).resolve(strict=True)
    page = browser.new_page(viewport={"width": 1366, "height": 900}, service_workers="block")
    page.set_default_timeout(5000)
    page.route("**/*", lambda route: serve_build(route, root, base))

    # Keep the discussion service offline, including during the opt-in test.
    embeds = []
    page.on("request", lambda request: embeds.append(request.url)
            if urlsplit(request.url).hostname == "joelvaneenwyk.disqus.com" else None)
    page.goto(base)
    page.locator("#search-toggle-desktop").click()
    page.get_by_role("combobox", name="Search this site").fill("Emscripten")
    page.locator(".suggestion-title").filter(has_text="Emscripten").first.click()
    expect(page).to_have_url(base + "2017-emscripten/")
    expect(page.get_by_role("heading", level=1)).to_contain_text("Emscripten")

    load_comments = page.get_by_role("button", name="Load comments")
    expect(load_comments).to_be_visible()
    if embeds:
        raise AssertionError("Disqus loaded before the reader opted in")
    load_comments.click()
    expect(page.locator("#comments-status")).to_contain_text("could not load")
    expect(load_comments).to_be_enabled()
    if embeds != ["https://joelvaneenwyk.disqus.com/embed.js"]:
        raise AssertionError(f"Unexpected Disqus requests: {embeds}")

    page.set_viewport_size({"width": 360, "height": 800})
    page.goto(base)
    if page.evaluate("document.documentElement.scrollWidth > window.innerWidth"):
        raise AssertionError(f"Home overflows a 360px viewport at {base}")

    menu = page.get_by_role("button", name="Menu")
    docs = page.get_by_role("link", name="Docs", exact=True)
    expect(menu).to_have_attribute("aria-expanded", "false")
    menu.press("Enter")
    expect(menu).to_have_attribute("aria-expanded", "true")
    expect(docs).to_be_visible()
    menu.press("Space")
    expect(menu).to_have_attribute("aria-expanded", "false")
    expect(docs).to_be_hidden()

    menu.click()
    page.get_by_role("combobox", name="Search this site").fill("Emscripten")
    expect(page.locator("#search-dropdown-mobile .suggestion-title").first).to_be_visible()
    page.locator("#search-cancel-mobile").click()
    expect(menu).to_have_attribute("aria-expanded", "false")

    menu.click()
    docs.click()
    expect(page).to_have_url(base + "categories/documentation/")
    page.get_by_role("link", name=re.compile("Incident report", re.I)).click()
    expect(page).to_have_url(base + "when-www-stopped-working/")
    expect(page.get_by_role("heading", level=1)).to_contain_text("Incident report")
    page.close()


if __name__ == "__main__":
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    pages = os.environ.get("PAGES_URL", "https://joelvaneenwyk.github.io/homepage/")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chrome)
        check_site(browser, "dist/www", "https://joelvaneenwyk.com/")
        check_site(browser, "dist/pages", pages)
        browser.close()
