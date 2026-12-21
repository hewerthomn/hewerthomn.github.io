# Portfolio — seleção estática curada

A página de portfólio usa dados localizados em `data/br/portfolio.yml` e `data/en/portfolio.yml`. Os projetos e as descrições são parte do build estático; não há consulta ao GitHub API, dependência de rede para preencher os cards, estrelas nem data de atualização.

## Seleção

A seção de destaque apresenta Paste Append, Panorama da Educação, Laravel Error Tracker, getLonLat e GeoPackage Replacer. Extensões e jogos ficam em uma seção própria. Snake Duino III, Wario Land com Unity e jQuery Consultar CEP permanecem na página como experimentos e projetos anteriores.

Paste Append é rotulado como prévia para testes locais; não é apresentado como extensão publicada na Chrome Web Store. Os cards com repositório mantêm os links para as páginas públicas do GitHub. A página em português e sua versão em inglês têm descrições e estados próprios.

## Como editar

Para adicionar ou retirar projetos, atualizar os dois arquivos de dados localizados e verificar nomes, descrição, estado, tags e links em ambos os idiomas. As imagens são opcionais; quando um card não tem imagem, ele usa um placeholder baseado no nome. Evite publicar texto como disponível/lançado até que haja um destino de uso público.

## Validação e rollback

O workflow do repositório compila as duas versões com Hugo e executa as validações existentes de SEO, migração, Pagefind e idioma. No preview do PR, revisar os cards em desktop/mobile, o contraste nos temas claro/escuro, a ordem das seções e cada link. Nenhum passo de deploy de produção é executado para o evento de pull request.

Antes do merge, feche o PR. Depois do merge, reverta o commit da fase e deixe o workflow normal da `main` publicar a versão anterior do portfólio.
