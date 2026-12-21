# Migração do Anatole para Poison — fase 1

- Base: `d8637201b407951db9c6432c096d5131c2eee221`.
- Tema: `lukeorth/poison`, gitlink fixado em `07485e85f0247518bc64ed0cc6fd6b39abe3d90d` (GPL-3.0).
- Mantidos: Hugo Extended 0.161.0, domínio, `dist/`, conteúdo, assets editoriais, dados do portfólio, Formspree, reCAPTCHA, Disqus, RSS, sitemap e GitHub Pages.
- A configuração GA4 agora usa `services.googleAnalytics.ID` e o partial de scripts do Poison, chamado somente no head.
- Idioma do HTML corrigido para pt-BR; idioma interno br e URLs existentes não mudam.
- A imagem padrão de compartilhamento passou a ser a foto existente do perfil, porque a antiga imagem genérica não estava presente na publicação.
- Poison usa CSS/JS próprios e não precisa de Dart Sass. Overrides antigos de head/navbar foram removidos; os demais são adaptados no projeto, não no submodule.
- Não inclui inglês, Pagefind, Mermaid adicional, Giscus, Ollama ou TTS.

## Validação e prévia

```sh
git submodule update --init --recursive
hugo version # 0.161.0 extended
hugo --gc --minify
python3 scripts/validate_seo.py dist
python3 scripts/validate_migration.py dist
hugo server
```

O manifesto de regressão foi capturado da branch gh-pages antes da migração. Compare os 194 caminhos publicados (HTML, XML, imagens e recursos de artigos), e inspecione o artefato poison-preview no Actions. Abra home, artigo com imagens, portfólio e contato; teste modo claro/escuro e layout mobile. Não envie mensagens pelo formulário durante teste automatizado; a entrega e o CAPTCHA precisam de validação funcional manual autorizada.

## Rollback

Antes do merge, basta fechar o PR: main e gh-pages permanecem intocados. Após eventual merge autorizado, reverta o commit de merge (`git revert -m 1 <SHA-do-merge>`) em uma branch de rollback, abra PR e restaure o submodule com `git submodule sync --recursive && git submodule update --init --recursive`. Confira o Hugo, Dart Sass e os scripts do workflow restaurado. A publicação só ocorre após merge autorizado na main. Não modifique gh-pages manualmente.
