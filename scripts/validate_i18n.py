"""Check the bilingual pilot and prevent untranslated articles from leaking into English."""
from pathlib import Path
from html.parser import HTMLParser
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
base = "https://hewerthomn.com.br"
errors = []


def check(condition, message):
    if not condition:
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


pairs = ["", "posts/", "posts/ondebus/", "about/", "contact/", "portfolio/", "search/"]
for route in pairs:
    for prefix, locale, other_prefix, other_locale in [
        ("", "pt-BR", "en/", "en-US"),
        ("en/", "en-US", "", "pt-BR"),
    ]:
        path = root / (prefix + route + "index.html")
        if not path.is_file():
            errors.append(f"Missing {path}")
            continue
        page = Page(path)
        check(page.has("html", lang=locale), f"{path}: lang")
        check(page.has("link", rel="canonical", href=base + "/" + prefix + route), f"{path}: canonical")
        check(page.has("link", rel="alternate", hreflang=other_locale, href=base + "/" + other_prefix + route), f"{path}: missing reciprocal alternate")
        check(page.has("a", hreflang=other_locale, href="/" + other_prefix + route), f"{path}: missing selector")
        check(page.has("link", rel="alternate", hreflang="x-default", href=base + "/" + route), f"{path}: x-default")

check(not (root / "en/posts/dino-lane/index.html").exists(), "Untranslated Dino Lane leaked")
source = Page(root / "posts/dino-lane/index.html")
check(not source.has("link", rel="alternate", hreflang="en-US"), "Fake English alternate for Dino Lane")
check(source.has("a", hreflang="en-US", href="/en/"), "Missing English home fallback")
page2 = Page(root / "page/2/index.html")
check(not page2.has("link", rel="alternate", hreflang="en-US"), "Page 2 has incorrect alternate")

article = Page(root / "en/posts/ondebus/index.html")
for image in ("01-primeiro-trajeto.png", "02-cadastro-rotas.png", "03-editor-rotas.png", "04-conferencia-pdf.png", "05-design-responsivo.png", "06-internet-explorer.png"):
    check(article.has("img", src="/posts/ondebus/" + image), "Missing shared image: " + image)
    check((root / "posts/ondebus" / image).is_file(), "Missing original image: " + image)
portfolio = Page(root / "en/portfolio/index.html")
check(sum(t == "img" and a.get("class") == "portfolio__image" for t, a in portfolio.tags) == 7, "English portfolio missing projects")
contact = Page(root / "en/contact/index.html")
check(contact.has("form", action="https://formspree.io/f/mleqpjgp", method="POST"), "English contact endpoint")
for name in ("email", "username", "_gotcha"):
    check(contact.has("input", name=name), "English contact missing " + name)
check(contact.has("textarea", name="message"), "English contact missing message")

for file in ("en/index.xml", "en/posts/index.xml"):
    rss = ET.parse(root / file)
    check(rss.findtext("./channel/language") == "en-US", f"{file}: wrong RSS locale")
    links = [node.text for node in rss.findall("./channel/item/link")]
    check(base + "/en/posts/ondebus/" in links, f"{file}: pilot missing")
    check(all(link.startswith(base + "/en/") for link in links), f"{file}: mixed language links")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print("Multilingual checks passed: seven page pairs, reciprocal hreflang, fallback, shared images, English RSS, contact, portfolio and search.")
