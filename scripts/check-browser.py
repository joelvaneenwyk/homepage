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


def check_main_links(header):
    links = header.get_by_role("link")
    names = ["Home", "Posts", "About", "GitHub"]
    expect(links).to_have_count(len(names))
    for index, name in enumerate(names):
        expect(links.nth(index)).to_have_accessible_name(name)


def check_game_credits(page):
    # The theme replaces the social icon placeholder with an SVG after load.
    social = page.locator(".home-profile .links")
    credits = social.get_by_role("link", name="MobyGames", exact=True)
    expect(credits).to_have_attribute("href", "https://www.mobygames.com/person/231132/joel-van-eenwyk/")
    expect(credits.locator("svg")).to_be_visible()
    expect(social.locator('a[title="LinkedIn"] + a')).to_have_accessible_name("MobyGames")


def check_site(browser, directory, base):
    print(f"Testing {directory} at {base}", flush=True)
    root = Path(directory).resolve(strict=True)
    # The portrait must load even if a reader disables scripts.
    static = browser.new_page(java_script_enabled=False, viewport={"width": 320, "height": 640})
    static.route("**/*", lambda route: serve_build(route, root, base))
    static.goto(base + "about/")
    portrait = static.locator("main img[alt='Joel Van Eenwyk']")
    expect(portrait).to_be_visible()
    if not portrait.evaluate("img => img.naturalWidth >= img.width"):
        raise AssertionError(f"About portrait missing or showing a placeholder at {base}")
    # Archive views are ordinary links and must work without JavaScript.
    static.goto(base + "posts/")
    views = static.get_by_role("navigation", name="Browse posts")
    expect(views.get_by_role("link")).to_have_text(["All posts", "Tags", "Categories", "Docs"])
    if static.evaluate("document.documentElement.scrollWidth > window.innerWidth"):
        raise AssertionError(f"Posts overflows a 320px viewport at {base}")
    views.get_by_role("link", name="Tags", exact=True).click()
    expect(static).to_have_url(base + "tags/")
    static.get_by_role("link", name=re.compile("^Programming ")).click()
    expect(static).to_have_url(base + "tags/programming/")
    expect(views.locator("[aria-current]")).to_have_text("Tags")
    views.get_by_role("link", name="Categories").click()
    expect(static).to_have_url(base + "categories/")
    static.get_by_role("link", name=re.compile("^News ")).click()
    expect(static).to_have_url(base + "categories/news/")
    expect(views.locator("[aria-current]")).to_have_text("Categories")
    views.get_by_role("link", name="All posts").click()
    expect(static).to_have_url(base + "posts/")
    static.get_by_role("link", name="Page 2", exact=True).click()
    expect(static).to_have_url(base + "posts/page/2/")
    expect(views.locator("[aria-current]")).to_have_text("All posts")
    static.close()

    page = browser.new_page(viewport={"width": 1366, "height": 900}, service_workers="block")
    page.set_default_timeout(5000)
    page.route("**/*", lambda route: serve_build(route, root, base))

    # Keep the discussion service offline, including during the opt-in test.
    embeds = []
    page.on("request", lambda request: embeds.append(request.url)
            if urlsplit(request.url).hostname == "joelvaneenwyk.disqus.com" else None)
    page.goto(base)
    check_game_credits(page)
    optional_scripts = 'script[src*="/lazysizes/"], script[src*="/clipboard/"], script[src*="/sharer/"]'
    expect(page.locator(optional_scripts)).to_have_count(0)
    header = page.get_by_role("navigation", name="Main", exact=True)
    check_main_links(header)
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

    page.goto(base + "2016-appveyor/")
    expect(page.locator(".code-header .copy").first).to_be_attached()
    expect(page.locator("[data-sharer]").first).to_be_attached()
    expect(page.locator('script[src*="/sharer/"]')).to_have_count(1)

    page.set_viewport_size({"width": 360, "height": 800})
    page.goto(base)
    check_game_credits(page)
    if page.evaluate("document.documentElement.scrollWidth > window.innerWidth"):
        raise AssertionError(f"Home overflows a 360px viewport at {base}")

    menu = page.get_by_role("button", name="Menu")
    posts = header.get_by_role("link", name="Posts", exact=True)
    expect(menu).to_have_attribute("aria-expanded", "false")
    menu.press("Enter")
    expect(menu).to_have_attribute("aria-expanded", "true")
    check_main_links(header)
    expect(posts).to_be_visible()
    menu.press("Space")
    expect(menu).to_have_attribute("aria-expanded", "false")
    expect(posts).to_be_hidden()

    menu.click()
    search = page.get_by_role("combobox", name="Search this site")
    search.fill("Emscripten")
    results = page.get_by_role("region", name="Search results")
    suggestions = results.get_by_role("listbox", name="Search suggestions")
    expect(suggestions).to_be_visible()
    expect(search).to_have_attribute("aria-controls", suggestions.get_attribute("id"))
    expect(search).to_have_attribute("aria-expanded", "true")
    expect(suggestions.get_by_role("link")).to_have_count(0)
    search.press("ArrowDown")
    selected = suggestions.get_by_role("option", selected=True)
    expect(search).to_have_attribute("aria-activedescendant", selected.get_attribute("id"))
    search.fill("zzzznomatch")
    expect(results.get_by_role("status")).to_contain_text("zzzznomatch")
    expect(suggestions).to_be_hidden()
    expect(search).to_have_attribute("aria-expanded", "false")
    expect(search).not_to_have_attribute("aria-activedescendant", re.compile(".+"))
    page.locator("#search-cancel-mobile").click()
    expect(menu).to_have_attribute("aria-expanded", "false")

    menu.click()
    posts.click()
    expect(page).to_have_url(base + "posts/")
    views = page.get_by_role("navigation", name="Browse posts")
    expect(views.locator("[aria-current]")).to_have_text("All posts")
    views.get_by_role("link", name="Docs").press("Enter")
    expect(page).to_have_url(base + "categories/documentation/")
    expect(views.locator("[aria-current]")).to_have_text("Docs")
    page.get_by_role("link", name=re.compile("Incident report", re.I)).click()
    expect(page).to_have_url(base + "when-www-stopped-working/")
    expect(page.get_by_role("heading", level=1)).to_contain_text("Incident report")
    # The menu can be taller than a landscape phone. Reach the final control.
    page.set_viewport_size({"width": 568, "height": 320})
    page.goto(base)
    menu.press("Enter")
    search = page.get_by_role("combobox", name="Search this site")
    search.press("Tab")
    expect(page.get_by_role("link", name="Home", exact=True)).to_be_focused()
    theme = page.get_by_role("button", name="Switch Theme")
    theme.scroll_into_view_if_needed()
    expect(theme).to_be_in_viewport()
    theme.press("Escape")
    expect(menu).to_be_focused()
    expect(menu).to_have_attribute("aria-expanded", "false")

    menu.click()
    page.set_viewport_size({"width": 768, "height": 1024})
    expect(page.locator("#menu-toggle-mobile")).to_have_attribute("aria-expanded", "false")
    expect(page.locator("body")).not_to_have_class(re.compile(r"\bblur\b"))
    page.goto(base)
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Skip to content")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("main")).to_be_focused()
    toggle = page.get_by_role("button", name="Search", exact=True)
    toggle.press("Space")
    expect(search).to_be_focused()
    search.press("Escape")
    expect(toggle).to_be_focused()
    expect(toggle).to_have_attribute("aria-expanded", "false")

    page.goto(base + "2016-appveyor/")
    title = page.get_by_role("button", name="yaml code")
    copy = page.get_by_role("button", name="Copy to clipboard")
    panel = page.locator(".highlight .table-wrapper")
    expect(title).to_have_attribute("aria-expanded", "true")
    expect(title).to_have_attribute("aria-controls", panel.get_attribute("id"))
    title.press("Enter")
    expect(title).to_have_attribute("aria-expanded", "false")
    expect(panel).to_have_js_property("inert", True)
    expect(copy).to_be_hidden()
    title.press("Space")
    expect(title).to_have_attribute("aria-expanded", "true")
    expect(panel).to_have_js_property("inert", False)
    page.keyboard.press("Tab")
    expect(copy).to_be_focused()
    # Check the selected text without changing the developer's clipboard.
    page.evaluate("""document.addEventListener("copy", event => {
        event.preventDefault();
        window.copied = getSelection().toString();
    }, {once: true})""")
    copy.press("Enter")
    expect(copy).to_be_focused()
    if page.evaluate("window.copied") != panel.locator("code").last.inner_text():
        raise AssertionError("Copy must select the code without line numbers")
    page.close()


if __name__ == "__main__":
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    pages = os.environ.get("PAGES_URL", "https://joelvaneenwyk.github.io/homepage/")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chrome)
        check_site(browser, "dist/www", "https://joelvaneenwyk.com/")
        check_site(browser, "dist/pages", pages)
        browser.close()
