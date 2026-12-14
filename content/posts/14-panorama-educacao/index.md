---
title: "Panorama da Educação — Explorando os dados abertos da educação brasileira"
slug: panorama-educacao
date: 2026-12-14
description: "Como desenvolvi um painel de código aberto com Python, Vue e mapas para explorar dados do Censo Escolar e do Ideb."
draft: true
images: ["panorama.svg"]
thumbnail: "posts/panorama-educacao/panorama.svg"
categories: ["Development"]
tags: ["python", "dados-abertos", "educação", "inep", "ideb", "geo", "vuejs", "leaflet"]
---

No último dia da Python Brasil 2026, durante a keynote do professor Fernando Masanori, surgiu a inspiração para mais um projeto pessoal.

Dessa vez, o assunto era educação. Mais especificamente, o que podemos fazer com os dados públicos sobre a educação brasileira.

O Inep disponibiliza uma quantidade enorme de informações sobre as escolas do país. Mas entre baixar os microdados do Censo Escolar e conseguir responder a uma pergunta aparentemente simples, como quantas escolas de um município têm acesso à água potável, existe um bocado de trabalho.

Foi daí que surgiu o **Panorama da Educação**.

<!--more-->

## Começando pelos dados

A primeira ideia era explorar a infraestrutura das escolas. Queria poder escolher um estado, um ano e um indicador e visualizar as diferenças entre os municípios no mapa.

Para isso, usei duas fontes principais: os microdados do Censo Escolar, do Instituto Nacional de Estudos e Pesquisas Educacionais Anísio Teixeira (Inep), e os dados geográficos e municipais do Instituto Brasileiro de Geografia e Estatística (IBGE).

Comecei por Rondônia, mas o processamento foi pensado para funcionar com qualquer unidade da Federação. Hoje o projeto tem dados de infraestrutura das 27 UFs, de 2020 a 2025.

Dá pra explorar informações sobre internet, água potável, saneamento, bibliotecas e outros recursos das escolas, filtrando por rede de ensino e localização urbana ou rural. Além do mapa, adicionei gráficos, comparações entre municípios, séries históricas e consulta por escola.

## Um painel sem API

Uma das coisas que quis experimentar nesse projeto foi uma arquitetura mais simples para disponibilizar os dados.

Em vez de criar uma API, configurar um banco de dados e manter um servidor respondendo às consultas, usei **Python** para fazer o trabalho pesado antes de publicar a aplicação.

O processamento baixa os arquivos das fontes oficiais, trata os dados, gera os agregados e grava os resultados em arquivos JSON e GeoJSON. Na outra ponta, a interface feita com Vue 3 e Vite consome esses arquivos diretamente, usando Leaflet para os mapas e Chart.js para os gráficos.

Assim, a aplicação pode ser publicada no próprio GitHub Pages, sem um backend em execução.

O processamento pode ser feito por estado:

```bash
python -m edu_panorama generate --uf RO --years 2020:2025
```

Ou para todas as UFs:

```bash
python -m edu_panorama generate --all --years 2020:2025
```

Isso não significa que o trabalho com os dados ficou simples. Só mudou o lugar onde ele acontece. Os arquivos precisam ser organizados de forma que o navegador não tenha que baixar o Brasil inteiro só porque alguém quer consultar um município de Rondônia.

## Escolas e matrículas: duas formas de olhar para o mesmo problema

Uma coisa que ficou interessante durante a evolução do projeto foi perceber que o percentual de escolas com determinado recurso não conta a história inteira.

Imagine duas escolas sem biblioteca: uma com 30 matrículas e outra com 500. Se eu olhar apenas a quantidade de escolas, as duas têm o mesmo peso.

Adicionei então uma segunda perspectiva ao painel: além de visualizar a proporção de escolas que possuem um recurso, é possível visualizar a proporção de matrículas em escolas que declararam não possuir aquele recurso.

São perguntas diferentes. E as respostas também podem ser bem diferentes.

Outro cuidado foi não transformar dados ausentes em zero. Uma escola que não respondeu a uma pergunta do Censo não é necessariamente uma escola sem aquele recurso. Da mesma forma, uma matrícula não informada não significa que a escola não tenha alunos.

Também é importante lembrar que esses indicadores descrevem as condições declaradas pelas escolas. Não permitem afirmar que cada estudante ficou individualmente sem acesso a determinado serviço.

## E se eu quiser acompanhar a mesma escola?

Comparar o percentual de escolas com internet em 2020 e em 2025 é interessante, mas não responde necessariamente se as mesmas escolas melhoraram nesse intervalo.

A composição da rede pode mudar de um ano para outro.

Por isso, criei uma área separada para comparar as escolas pelo código do Inep. Nela, é possível identificar unidades que passaram a declarar determinado recurso, deixaram de declará-lo ou permaneceram na mesma situação.

As escolas sem informação válida em um dos períodos ficam separadas da comparação. Entradas e saídas da base ativa também são tratadas à parte, porque não significam necessariamente que uma escola foi inaugurada ou fechada.

Para permitir essas consultas sem deixar a interface ocupada processando todos os registros, utilizei um Web Worker. Ele carrega os dados da UF selecionada e realiza os cálculos em outra thread, mantendo os arquivos necessários em memória.

## E o Ideb?

Depois da infraestrutura, adicionei uma área de desempenho educacional com o **Índice de Desenvolvimento da Educação Básica (Ideb)**.

Usei os resultados oficiais publicados pelo Inep para as edições de 2021, 2023 e 2025. É possível consultar as notas por estado, município e escola, nas etapas de anos iniciais, anos finais e ensino médio, conforme a disponibilidade das informações.

Aqui apareceu outro detalhe importante: a nota oficial de um município não deve ser calculada simplesmente fazendo a média das notas de suas escolas. O painel utiliza a nota publicada pelo Inep para aquele território.

O processamento do Ideb também é independente do processamento de infraestrutura. Assim, consigo atualizar uma fonte sem precisar gerar novamente todos os dados da outra.

Incluí no repositório uma [documentação da conferência dos resultados](https://github.com/hewerthomn/panorama-educacao/blob/main/docs/ideb-validation.md), com amostras comparadas diretamente com as planilhas oficiais, além de testes automatizados para o processamento e a interface.

A ideia de colocar infraestrutura e desempenho no mesmo projeto é facilitar a exploração dessas informações, não sugerir uma relação de causa e efeito entre elas.

## Um projeto aberto

O Panorama da Educação é um projeto de código aberto. Quem quiser explorar os dados, verificar como os indicadores são calculados, sugerir melhorias ou contribuir com novos recursos pode acessar o repositório.

- [Acesse o Panorama da Educação](https://hewerthomn.github.io/panorama-educacao/)
- [Código-fonte no GitHub](https://github.com/hewerthomn/panorama-educacao)
- [Guia de contribuição](https://github.com/hewerthomn/panorama-educacao/blob/main/CONTRIBUTING.md)
- [Reporte um problema ou sugira uma melhoria](https://github.com/hewerthomn/panorama-educacao/issues/new)

As fontes utilizadas também são públicas:

- [Microdados do Censo Escolar — Inep](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-escolar)
- [Resultados oficiais do Ideb — Inep](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados/2005-2025)
- [Serviço de dados do IBGE](https://servicodados.ibge.gov.br/)

## O que ficou dessa experiência

Gosto desse tipo de projeto porque ele reúne algumas coisas com as quais gosto de trabalhar: programação, dados e mapas.

Mas, nesse caso, tão importante quanto colocar uma informação no mapa foi entender o que ela realmente representa. O jeito de calcular um percentual, de tratar uma resposta ausente ou de comparar duas escolas muda completamente o significado do resultado.

Os dados já estavam disponíveis. O que tentei fazer com o Panorama da Educação foi diminuir um pouco a distância entre esses arquivos e as perguntas que podemos fazer a partir deles.

E, de quebra, ainda arrumei mais um motivo pra brincar com Python.
