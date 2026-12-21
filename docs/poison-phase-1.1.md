# Poison — estabilização pós-PR #47

Sobrescritas locais; não atualizar o gitlink, alterar URLs, publicar antecipadamente ou editar o conteúdo dos artigos. Hugo 0.161.0 extended; saída dist.

## Contato (bloqueio operacional antes do merge)

A chave pública anterior é inválida em produção. O padrão deste PR usa CAPTCHA hospedado pelo Formspree, preservando POST, campos, honeypot e endpoint. Não desative CAPTCHA no painel. Em Settings > Spam protection, confirme CAPTCHA habilitado e a solução hospedada padrão, em vez de Custom reCAPTCHA ligado à chave antiga. A verificação pode ocorrer após envio. Nenhuma configuração do serviço foi alterada neste PR. Referência: https://help.formspree.io/articles/form-and-project-settings/recaptcha-settings . Para continuar com widget próprio, configure uma chave pública v2 válida para hewerthomn.com.br em contactFormReCaptcha e a secret correspondente somente no painel Formspree; a secret nunca vai ao repositório. Nesse caso adapte os checks para validar o modo custom explicitamente.

## Validação

- `hugo --gc --minify` (Hugo extended 0.161.0)
- `python3 scripts/validate_seo.py dist`
- `python3 scripts/validate_migration.py dist`
- Preview do Actions: conferir desktop e larguras 320, 390, 768px; abrir/fechar menu com teclado; alternar tema e navegar; acessar sumário e links de tags; confirmar tags do portfólio; verificar artigo sem sumário; confirmar RSS e GA4. Fazer um envio autorizado do formulário após revisar a configuração Formspree, antes de considerar o incidente resolvido.

## Rollback

Antes do merge, basta fechar o PR. Após merge, reverter o commit de merge e deixar o workflow normal de main publicar a versão anterior. Se houver mudança no painel Formspree, revertê-la separadamente apenas se necessário, preservando proteção contra spam.

## Fora do escopo

Redimensionamento/WebP de imagens estáticas, Lighthouse/axe, revisão editorial da página Sobre, internacionalização real, Pagefind, Mermaid, Giscus, API GitHub, Ollama, TTS. Manter URLs, RSS, portfólio, GA4 e submodule; somente descrição de portfólio ajustada.
