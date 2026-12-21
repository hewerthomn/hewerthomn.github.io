# Phase 2 — PT-BR / EN-US

Default language stays `br` (locale pt-BR), no prefix; English is `en` (locale en-US) at /en/. Do not rename the existing Portuguese files, change slugs, enable automatic language redirects or duplicate untranslated pages.

## Authoring

A translated leaf bundle uses `index.en.md` next to `index.md`; branch bundles use `_index.en.md`. Retain the original slug, date, and factual content. The pilot is `content/posts/1-ondebus/index.en.md`, a complete editorial translation prepared for review (not machine-translated using Ollama). The screenshots use explicit root-relative paths to the Portuguese bundle, so existing asset URLs remain valid and no new binaries are committed. Review captions, links, technical terminology, and English prose before publishing. New articles without English translations stay solely in Portuguese. The EN selector falls back to the English homepage, with an accessible label indicating this; it does not emit false SEO alternate tags. Pagination beyond page one does not advertise a translation.

Home, About, Contact, and the manually curated Portfolio have English counterparts. The latter uses `data/en/portfolio.yml` with the same project links/images. Keep the data aligned when editing projects. Both languages share GA4, Formspree and the pinned Poison submodule. Disqus stays as-is; comment threads may be distinct per translated URL.

Native Hugo multilingual sitemap index and per-language RSS; alternates are reciprocal with locale tags pt-BR, en-US and x-default pointing at the original PT page. No automatic translation, search, new tracking, or TTS in this phase.

## Validate

`hugo --gc --minify` with Hugo 0.161.0 extended, then `python3 scripts/validate_seo.py dist`, `python3 scripts/validate_migration.py dist`, and `python3 scripts/validate_i18n.py dist`. The existing PR workflow uploads a preview without deploying. Inspect desktop and mobile navigation, both languages, the pilot article and image links, and fallback from untranslated posts. The actual Formspree send remains a manual authorized test.

## Rollback

Close the PR before merging; after merge, revert its merge commit and allow the existing main deploy to restore the previous output. Verify that generated /en/ paths are removed by the existing deployment action. Portuguese URLs remain intact.

References: https://gohugo.io/content-management/multilingual/ and https://gohugo.io/methods/page/translations/ .
