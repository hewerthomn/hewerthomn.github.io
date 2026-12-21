"""Validate generated Pagefind assets and the localized search entry points."""
from pathlib import Path
from html.parser import HTMLParser
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def has(self, tag, **attrs):
        return any(t == tag and all(a.get(k) == v for k, v in attrs.items()) for t, a in self.tags)


for asset in ("pagefind/pagefind-component-ui.js", "pagefind/pagefind-component-ui.css"):
    check((root / asset).is_file(), f"Missing generated asset: {asset}")

for route, lang in (("search/", "pt-BR"), ("en/search/", "en-US")):
    path = root / route / "index.html"
    check(path.is_file(), f"Missing localized search page: {path}")
    if not path.is_file():
        continue
    page = Page(path)
    check(page.has("html", lang=lang), f"{path}: wrong language")
    check(page.has("pagefind-searchbox"), f"{path}: search component missing")
    check(page.has("script", src="/pagefind/pagefind-component-ui.js", type="module"), f"{path}: Pagefind UI loader missing")
    check(page.has("link", href="/pagefind/pagefind-component-ui.css", rel="stylesheet"), f"{path}: Pagefind stylesheet missing")
    check(page.has("meta", name="robots", content="noindex,follow"), f"{path}: search page should not be indexed")

home = root / "index.html"
if home.is_file():
    page = Page(home)
    check(page.has("main", **{"data-pagefind-body": None}), "Main content boundary missing")
    check(page.has("aside", **{"data-pagefind-ignore": None}), "Sidebar should be excluded from index")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print("Pagefind checks passed: generated UI assets, language-specific search routes and indexing boundaries.")
