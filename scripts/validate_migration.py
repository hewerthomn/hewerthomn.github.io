"""Regression checks for the Poison migration (no network)."""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

root = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
baseline = json.loads((Path(__file__).parent.parent / "tests/legacy-published-paths.json").read_text())
errors = []

def check(ok, message):
    if not ok:
        errors.append(message)

class HTML(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
    def has(self, tag, **attrs):
        return any(t == tag and all(a.get(k) == v for k, v in attrs.items()) for t, a in self.tags)

for path in baseline:
    check((root / path).is_file(), f"Legacy published file missing: {path}")

for path in root.rglob("*.html"):
    html = HTML(path)
    if any(t == "meta" and (a.get("http-equiv") or "").lower() == "refresh" for t, a in html.tags):
        continue
    if html.has("main", id="main-content"):
        check(html.has("a", href="#main-content", **{"class": "skip-link"}), f"{path}: skip link missing")
        check(html.has("main", id="main-content", tabindex="-1"), f"{path}: focusable main missing")
        check(html.has("details", **{"class": "mobile-sidebar-menu"}), f"{path}: mobile navigation missing")
        check(html.has("button", **{"aria-pressed": "false"}), f"{path}: accessible theme control missing")
    locale = "en-US" if path.relative_to(root).parts[0] == "en" else "pt-BR"
    check(html.has("html", lang=locale), f"{path}: incorrect language")
    if html.has("main", id="main-content"):
        check(html.has("nav", **{"class": "language-switcher"}), f"{path}: missing language selector")
    scripts = [a.get("src", "") for t, a in html.tags if t == "script"]
    ga = [src for src in scripts if "googletagmanager.com/gtag/js" in src]
    check(len(ga) == 1 and "G-N71B9TETZQ" in ga[0], f"{path}: expected exactly one GA4 loader, got {ga}")

for path in ["posts/panorama-educacao/index.html", "posts/sabedeus/index.html"]:
    check(not (root / path).exists(), f"Draft leaked: {path}")

if (root / "contact/index.html").is_file():
    contact = HTML(root / "contact/index.html")
    check(contact.has("form", action="https://formspree.io/f/mleqpjgp", method="POST"), "Contact form endpoint/method missing")
    for name in ("username", "email", "_gotcha"):
        check(contact.has("input", name=name), f"Contact field missing: {name}")
    check(contact.has("textarea", name="message"), "Contact message field missing")
    check(not any(t == "div" and a.get("data-sitekey") for t, a in contact.tags), "Unexpected custom CAPTCHA in default build")
    check(not any(t == "script" and "recaptcha/api.js" in a.get("src", "") for t, a in contact.tags), "Unexpected reCAPTCHA loader in hosted mode")
    check(contact.has("input", name="_gotcha", tabindex="-1"), "Contact honeypot missing")

if (root / "portfolio/index.html").is_file():
    portfolio = HTML(root / "portfolio/index.html")
    check(portfolio.has("ul", **{"class": "tags portfolio-tags"}), "Portfolio tags missing")
    check(all(a.get("alt") and a.get("alt") != "Portfólio" for t, a in portfolio.tags if t == "img" and a.get("class") == "portfolio__image"), "Portfolio image alt missing")
    for name in ("dino-lane.png", "getlonlat.png", "jquery-consultar-cep.png", "laravel-error-tracker.png", "lero-lero.png", "snake-duino-3.jpg", "wario-land-unity.png"):
        check(portfolio.has("img", src="/images/portfolio/" + name), f"Portfolio image missing: {name}")

if (root / "index.html").is_file():
    home = HTML(root / "index.html")
    check(sum(t == "h1" for t, a in home.tags) == 1, "Home should have one H1")
    check(any(t == "h2" and a.get("class") == "post-title" for t, a in home.tags), "Home post headings should be H2")
    for url in ("/", "/posts/", "/portfolio/", "/contact/", "/about/", "/page/2/"):
        check(home.has("a", href=url), f"Home navigation missing {url}")

for path in ("index.xml", "posts/index.xml"):
    if (root / path).is_file():
        feed = ET.parse(root / path)
        from email.utils import parsedate_to_datetime
        dates = [parsedate_to_datetime(node.text) for node in feed.findall("./channel/item/pubDate")]
        last_build = feed.findtext("./channel/lastBuildDate")
        check(bool(dates and last_build and parsedate_to_datetime(last_build) == max(dates)), f"{path}: lastBuildDate not latest item")
        links = [node.text for node in feed.findall("./channel/item/link")]
        for url in ("https://hewerthomn.com.br/posts/dino-lane/", "https://hewerthomn.com.br/posts/ondebus/"):
            check(url in links, f"{path}: missing RSS entry {url}")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"Poison migration checks passed: {len(baseline)} legacy published paths, GA4, contact, portfolio, RSS and drafts.")
