"""
tests for US11 light and dark mode: every page ships the toggle and the theme script, the
stylesheet follows the os setting and lets an explicit choice override it, and the script
applies and saves the choice in the browser. the in-browser behaviour has a manual QA script.

Authors: Aden Lytle
"""

import re
from pathlib import Path

import pytest

STATIC = Path(__file__).resolve().parents[1] / "src" / "app" / "static"
THEME_CSS = STATIC / "css" / "theme.css"
THEME_JS = STATIC / "js" / "theme.js"

SIGNED_OUT_PAGES = ["/login", "/register"]
SIGNED_IN_PAGES = [
    "/",
    "/projects/1/board",
    "/projects/1/backlog",
    "/projects/1/sprints",
    "/projects/1/members",
]
COLOUR_TOKENS = ["--bg", "--fg", "--card", "--muted", "--muted-fg", "--border", "--primary"]


def css_block(css: str, selector: str) -> str:
    """return the declarations of the first rule whose selector is exactly `selector`."""
    match = re.search(re.escape(selector) + r"\s*\{([^{}]*)\}", css)
    assert match, f"no rule for {selector}"
    return match.group(1)


def declarations(block: str) -> dict:
    """parse `name: value;` pairs out of a css block."""
    pairs = re.findall(r"([-\w]+)\s*:\s*([^;]+);", block)
    return {name: value.strip() for name, value in pairs}


def get_page(client, url: str) -> str:
    """fetch a page, failing the test unless it rendered, and return its html."""
    resp = client.get(url)
    assert resp.status_code == 200, url
    return resp.get_data(as_text=True)


@pytest.fixture()
def owner_client(auth_client):
    """a client signed in as the seeded project owner."""
    return auth_client("alex")


# US11.1 - with no saved choice, every page follows the os light or dark setting


@pytest.mark.parametrize("url", SIGNED_OUT_PAGES)
def test_us11_1_signed_out_pages_have_no_forced_theme(client, url):
    """signed-out pages leave <html> without data-theme, so the os setting decides."""
    html = get_page(client, url)
    assert re.search(r"<html[^>]*>", html).group(0) == '<html lang="en">'
    assert "data-theme" not in html


@pytest.mark.parametrize("url", SIGNED_IN_PAGES)
def test_us11_1_signed_in_pages_have_no_forced_theme(owner_client, url):
    """signed-in pages also render without a server-chosen theme."""
    html = get_page(owner_client, url)
    assert "data-theme" not in html
    assert "css/theme.css" in html


def test_us11_1_stylesheet_follows_os_dark_setting():
    """theme.css switches to the dark tokens under prefers-color-scheme: dark."""
    css = THEME_CSS.read_text()
    media = re.search(r"@media \(prefers-color-scheme: dark\)\s*\{(.*?)\n\}", css, re.S)
    assert media, "no prefers-color-scheme: dark media query"
    dark = declarations(css_block(media.group(1), ':root:not([data-theme="light"])'))
    for token in COLOUR_TOKENS:
        assert token in dark
    assert dark["color-scheme"] == "dark"


def test_us11_1_light_is_the_default_tokens():
    """outside the media query, :root carries the light tokens."""
    light = declarations(css_block(THEME_CSS.read_text(), ":root"))
    assert light["--bg"] == "#ffffff"
    assert light["color-scheme"] == "light"


# US11.2 - the toggle in the navigation switches the theme without reloading


@pytest.mark.parametrize("url", SIGNED_OUT_PAGES)
def test_us11_2_signed_out_pages_show_toggle(client, url):
    """signed-out pages have the toggle button and load the theme script."""
    html = get_page(client, url)
    assert 'id="theme-toggle"' in html
    assert "js/theme.js" in html


@pytest.mark.parametrize("url", SIGNED_IN_PAGES)
def test_us11_2_signed_in_pages_show_toggle(owner_client, url):
    """signed-in pages have the toggle button in the top bar and load the theme script."""
    html = get_page(owner_client, url)
    header = html[html.index('<header class="topbar">'):html.index("</header>")]
    assert 'id="theme-toggle"' in header
    assert "js/theme.js" in html


def test_us11_2_toggle_is_an_accessible_button(client):
    """the toggle is a real button (no form, no reload) with an accessible name and state."""
    html = get_page(client, "/login")
    button = re.search(r'<button[^>]*id="theme-toggle"[^>]*>', html).group(0)
    assert 'type="button"' in button
    assert 'aria-label="Toggle dark mode"' in button
    assert 'aria-pressed="false"' in button


def test_us11_2_theme_script_loads_before_first_paint(client):
    """the script is in <head> without defer or async, so a saved choice applies before paint."""
    html = get_page(client, "/login")
    head = html[:html.index("</head>")]
    tag = re.search(r"<script[^>]*js/theme\.js[^>]*>", head)
    assert tag, "theme.js is not loaded in <head>"
    assert "defer" not in tag.group(0) and "async" not in tag.group(0)


def test_us11_2_theme_script_is_served(client):
    """the static theme script is served to the browser."""
    resp = client.get("/static/js/theme.js")
    assert resp.status_code == 200
    assert b"theme-toggle" in resp.data
    resp.close()


def test_us11_2_explicit_dark_overrides_os_light():
    """data-theme="dark" applies the same dark tokens as the os dark setting."""
    css = THEME_CSS.read_text()
    media = re.search(r"@media \(prefers-color-scheme: dark\)\s*\{(.*?)\n\}", css, re.S).group(1)
    os_dark = declarations(css_block(media, ':root:not([data-theme="light"])'))
    explicit_dark = declarations(css_block(css, ':root[data-theme="dark"]'))
    assert explicit_dark == os_dark


def test_us11_2_explicit_light_overrides_os_dark():
    """the os dark rule excludes data-theme="light", so an explicit light choice wins."""
    css = THEME_CSS.read_text()
    media = re.search(r"@media \(prefers-color-scheme: dark\)\s*\{(.*?)\n\}", css, re.S).group(1)
    assert re.search(r":root:not\(\[data-theme=\"light\"\]\)\s*\{", media)
    assert re.search(r"^:root\s*\{", media, re.M) is None


def test_us11_2_toggle_sets_data_theme_on_html():
    """the script flips data-theme on <html> in place rather than reloading the page."""
    js = THEME_JS.read_text()
    assert 'root.setAttribute("data-theme", next)' in js
    assert "location.reload" not in js
    assert 'addEventListener("click", toggleTheme)' in js


# US11.3 - the choice is kept across pages and later visits in the same browser


def test_us11_3_choice_is_saved_in_local_storage():
    """the script saves the choice in localStorage and reads it back on every page load."""
    js = THEME_JS.read_text()
    assert "localStorage.setItem(STORAGE_KEY, theme)" in js
    assert "localStorage.getItem(STORAGE_KEY)" in js
    assert 'root.setAttribute("data-theme", saved)' in js


def test_us11_3_storage_errors_are_handled():
    """blocked storage (private mode) never breaks the page: both accesses are in try/catch."""
    js = THEME_JS.read_text()
    assert js.count("try {") >= 2
    assert js.count("catch (err)") >= 2
