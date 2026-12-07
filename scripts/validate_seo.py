"""Check the published Hugo output without network calls or dependencies."""
import json
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

BASE = "https://hewerthomn.com.br"
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def normalized(url):
    parts = urlsplit(url)
    return (parts.scheme, parts.netloc, unquote(parts.path or "/"),
            parts.query, parts.fragment)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonicals = []
        self.refresh = []
        self.jsonld = []
        self._script = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and "canonical" in (attrs.get("rel") or "").lower().split():
            self.canonicals.append(attrs.get("href") or "")
        if tag == "meta" and (attrs.get("http-equiv") or "").lower() == "refresh":
            self.refresh.append(attrs.get("content") or "")
        if tag == "script" and (attrs.get("type") or "").lower() == "application/ld+json":
            self._script = []

    def handle_data(self, data):
        if self._script is not None:
            self._script.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._script is not None:
            self.jsonld.append("".join(self._script))
            self._script = None


def expected_url(path):
    relative = path.relative_to(ROOT).as_posix()
    return BASE + "/" + (relative[:-len("index.html")] if relative.endswith("index.html") else relative)


pages = {}
for path in sorted(ROOT.rglob("*.html")):
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    page.close()
    url = normalized(expected_url(path))
    pages[url] = page
    check(len(page.canonicals) == 1, f"{path}: expected exactly one canonical")
    if len(page.canonicals) == 1:
        actual = normalized(page.canonicals[0])
        if page.refresh:
            # Hugo's page/1 and any intentional aliases are not indexable pages.
            check(actual[:2] == normalized(BASE)[:2], f"{path}: alias canonical outside primary origin")
        else:
            check(actual == url, f"{path}: canonical {page.canonicals[0]!r}, expected {expected_url(path)!r}")
    for raw in page.jsonld:
        try:
            data = json.loads(raw)
            check(isinstance(data, (dict, list)), f"{path}: JSON-LD is not an object or array")
        except ValueError as exc:
            errors.append(f"{path}: invalid JSON-LD: {exc}")

check(normalized(BASE + "/") in pages, "Missing home page")
sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
urls = [element.text or "" for element in sitemap.findall("{*}url/{*}loc")]
check(bool(urls), "Empty sitemap")
seen = set()
for url in urls:
    key = normalized(url)
    check(key[:2] == normalized(BASE)[:2], f"Sitemap: unexpected origin {url}")
    check(key not in seen, f"Sitemap: duplicate {url}")
    seen.add(key)
    page = pages.get(key)
    check(page is not None, f"Sitemap: missing HTML file for {url}")
    if page is not None:
        check(not page.refresh, f"Sitemap: redirect page {url}")
        check(len(page.canonicals) == 1 and normalized(page.canonicals[0]) == key,
              f"Sitemap: noncanonical URL {url}")

for key, page in pages.items():
    if page.refresh and len(page.canonicals) == 1:
        target = normalized(page.canonicals[0])
        check(target in pages and not pages[target].refresh,
              f"Alias {key[2]}: canonical target not a published content page")

robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
check(f"Sitemap: {BASE}/sitemap.xml" in robots.splitlines(),
      "robots.txt: missing sitemap declaration")
check((ROOT / "CNAME").read_text(encoding="utf-8").strip() == urlsplit(BASE).netloc,
      "CNAME: unexpected domain")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"SEO validation passed: {len(pages)} HTML pages, {len(urls)} sitemap URLs.")
