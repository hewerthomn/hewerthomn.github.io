# Fase 4 — Mermaid nos artigos

Esta fase habilita diagramas escritos em Mermaid dentro dos artigos Hugo, em português e inglês, sem alterar os endereços atuais nem ativar comentários novos.

## Como escrever

Use um bloco de código cercado identificado como `mermaid`:

```mermaid
flowchart LR
  A[Escrever no Markdown] --> B[Hugo gera HTML]
  B --> C[Mermaid desenha o diagrama]
```

O bloco permanece como fonte legível se o módulo Mermaid não puder ser carregado. Em artigos sem diagramas, o script de Mermaid não é incluído.

## Integração e tema

O Hugo render hook específico transforma somente blocos `mermaid` em elementos que o renderizador reconhece. O carregador local é incluído apenas quando um artigo contém esse bloco. Ele importa a distribuição ESM oficial do Mermaid 13.0.0 pelo jsDelivr e usa um nível de segurança restrito.

Como o site é estático, o navegador precisa buscar Mermaid no jsDelivr na primeira abertura de um artigo com diagramas. Esse pedido não ocorre nas demais páginas. O renderizador escolhe o tema claro/escuro atual do site e redesenha os diagramas quando o leitor alterna o tema. Em caso de falha de rede ou sintaxe, o código de origem continua disponível.

## Verificação

O workflow de PR compila o site com Hugo 0.161.0 e executa as validações existentes de Pagefind, SEO, migração e saída PT/EN. Na revisão do preview, verificar artigos com diagramas nos dois idiomas, desktop e celular, tema claro e escuro, além de uma página sem diagramas para confirmar que o carregador não foi incluído nela.

## Rollback

Antes do merge, feche o PR. Depois do merge, reverta o commit da fase e deixe o workflow normal da `main` publicar o site anterior. A reversão remove o render hook, o carregador e os estilos; os artigos existentes e suas URLs permanecem intactos.
