# Phase 3 — Pagefind

Pagefind runs after Hugo generates `dist/`, and before artifact upload or the production deploy step. The CLI is pinned to 1.6.0 via npx; no runtime server, database, or production-side indexing is introduced. The generated static bundle is deployed with the Pages site.

## Search UX and language isolation

The `/search/` and `/en/search/` pages use Pagefind's web-component UI. The interface detects the page's HTML language and loads only that language's index. Portuguese content remains at existing routes; translated content is found from English. Pagefind provides the search component, keyboard navigation and UI translations. The search page is excluded from the search index and sitemap, so queries do not return the search screen itself.

Indexing is scoped to the main content area; sidebar navigation and footer UI are excluded. Article body, titles, tags and metadata remain available to search. Drafts continue to be omitted by Hugo's production build.

## Validation

CI runs `hugo --gc --minify`, `npx --yes pagefind@1.6.0 --site dist`, then the Pagefind, SEO, migration, and bilingual regression validators. Check that `dist/pagefind/pagefind-component-ui.js` and its CSS exist; both localized routes should load the component, carry their correct HTML language, and be excluded from indexing. Review the PR preview on desktop/mobile and search for a Portuguese-only term, an English-only phrase, a project name, and a technology term; confirm results stay in the selected language.

## Rollback

Close the PR before merging. After merge, revert the PR commit and let the regular main workflow publish the prior Hugo output. This removes the Pagefind UI, generated bundle, and search routes together. All existing URLs remain unchanged.

## Deferred

Mermaid, Giscus, GitHub portfolio API, Ollama translation automation, and local PT/EN TTS remain for later phases.
