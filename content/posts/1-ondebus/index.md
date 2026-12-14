---
title: "OndeBus — Entre ônibus, mapas e código"
slug: ondebus
date: 2026-12-14
description: "A história do UdiBus e do OndeBus, cinco versões de um projeto independente de transporte público que começou em Uberlândia, em 2012, e virou meu laboratório de desenvolvimento e geoprocessamento."
draft: false
images: ["05-design-responsivo.png"]
thumbnail: "posts/ondebus/05-design-responsivo.png"
cover:
  image: "05-design-responsivo.png"
  alt: "UdiBus em um computador, tablet e smartphone em 2012"
  relative: true
  hiddenInList: false
  hiddenInSingle: true
categories: ["Development"]
tags: ["php", "geo", "laravel", "cakephp", "postgresql", "postgis", "openlayers", "maps", "transporte"]
---

O OndeBus nasceu depois. Antes dele, existiu o **UdiBus**.

E antes do UdiBus existir como projeto, ele existia como uma dúvida chata que aparece do nada e não vai embora:

> Quais linhas passam nesse ponto aqui?

Encontrei um documento que comecei a escrever em 24 de junho de 2012, com algumas anotações sobre o desenvolvimento do UdiBus. Revisitar aquele material, junto com o código das versões seguintes, é quase uma viagem no tempo. Dá pra ver como o projeto mudou e como eu também fui mudando como programador.

<!--more-->

## UdiBus — Uberlândia, 2012

No final de março de 2012 eu tinha começado a trabalhar como programador PHP em uma empresa de desenvolvimento de sites em Uberlândia, Minas Gerais.

Todo dia era o mesmo ritual: pegar um ônibus até o Terminal Central, depois outro até o trabalho. Uns **40 minutos** em média.

Até que, alguns dias depois, descobri que, se eu caminhasse uns 10 minutos a mais até outro ponto, chegaria muito mais rápido.

Fiz o teste. Deu certo.

O trajeto caiu para uns **20 minutos**, os ônibus vinham mais vazios e eu ainda ganhava tempo pra ler um pouco mais do livro de TDD (Test-Driven Development, ou desenvolvimento orientado a testes). Na época eu estava me achando muito disciplinado. 😄

No caminho até esse novo ponto, eu passava por vários outros pontos de ônibus, mas não fazia ideia de quais linhas passavam por ali. Dia após dia, a mesma dúvida voltava.

![Mapa de Uberlândia com o trajeto que eu conhecia](01-primeiro-trajeto.png)

*Essa era a única rota que eu conhecia...*

Nascia a ideia do UdiBus: uma aplicação Web para exibir, no mapa, as rotas e os pontos das linhas de ônibus de Uberlândia. Era um projeto independente, sem vínculo com a prefeitura ou com empresas de transporte. Na época, o endereço divulgado era `udibus.com.br/app`.

## UdiBus 1 — O primeiro mapa

No emprego novo ainda não tinham me passado trabalho direito, então fui pesquisar APIs de mapas.

A primeira coisa que olhei foi a API do Google Maps, mas não encontrei nela o que precisava para a ideia que tinha naquele momento. Aí esbarrei no **OpenLayers**, consegui desenhar coisas no mapa e pensei: opa, dá pra fazer!

Cheguei em casa e comecei a trabalhar mais na ideia. Depois de um mês na empresa e de uma experiência ruim, decidi sair e me dedicar ao projeto.

Sim, isso foi meio doido. (Mas foi divertido.)

Eu tinha feito recentemente um curso básico de **CakePHP**, então foi ele. O banco de dados era **PostgreSQL com PostGIS**, para armazenar os pontos e as linhas. No mapa, OpenLayers. No layout, Twitter Bootstrap (era assim que eu chamava o Bootstrap na época).

Nesse meio tempo aprendi muito JavaScript. Antes eu vivia no jQuery básico e achava que dominava o mundo. Aí fui brincar com templates, organização de código e até usei HandlebarsJS.

No documento de 2012 eu escrevi que um dia ainda queria chegar aos frameworks JavaScript. Mais adiante essa parte ia mudar bastante.

## UdiBus 2 — Reescreve tudo, agora vai

Quando decidi levar o UdiBus a sério, revisei e reescrevi o projeto seguindo melhor as convenções do CakePHP.

A ambição da segunda versão era mostrar também o local exato dos ônibus no mapa. Na época eu já tinha lido sobre o uso de GPS nos coletivos de Uberlândia. Só tinha um pequeno detalhe: eu não tinha acesso às informações de localização dos veículos.

Ou seja, era possível... quando você tem o dado.

## O trabalho chato: desenhar rotas e pontos

De acordo com minhas anotações da época, aproximadamente um quarto do tempo de desenvolvimento do UdiBus foi dedicado a uma atividade que não era programar: **popular o mapa**.

Uma rota tinha, em média, uns 18 km. Desenhá-la e cadastrar os pontos ao longo do caminho levava facilmente uma hora, isso se você não abrisse nenhuma aba do navegador só pra respirar (o que era praticamente impossível).

Além de demorado, era difícil. Muitas vezes eu tinha que decifrar o mapa de referência em PDF e recorrer aos nomes das ruas escritos no documento.

![Painel UdiBus ao lado do mapa de referência durante o cadastramento](02-cadastro-rotas.png)

*Chato, difícil, demorado, haja motivação... eu já tava vendo rostos nas rotas @_@*

Depois de uma semana sofrida cadastrando rotas e pontos, parei e voltei a programar. Dessa vez, para melhorar as ferramentas de cadastro. Implementei uma forma de corrigir uma rota sem precisar refazê-la inteira e outros detalhes para agilizar o processo.

![Editor de itinerários do UdiBus](03-editor-rotas.png)

*Ahá! Agora eu posso editar as rotas em vez de refazê-las! :D*

Quando uma rota era longa e tinha caminhos alternativos, eu costumava dividi-la em duas ou mais. Depois de cadastrar os itinerários, associava os pontos de parada à respectiva linha de ônibus e conferia o resultado com o PDF.

![Conferência do itinerário cadastrado com o mapa em PDF](04-conferencia-pdf.png)

*Depois de cadastrar tudo, checar se está como no PDF.*

Não adiantava ter uma aplicação funcionando perfeitamente se não tivesse dados pra mostrar. E conseguir esses dados dava mais trabalho do que eu imaginava quando comecei.

## Mobile (que quase foi) e o responsivo que aconteceu

Inicialmente pensei em criar uma versão exclusivamente mobile usando jQuery Mobile, mas só faria isso depois de terminar o painel administrativo. E o painel virou um buraco sem fundo.

Como já estava usando Bootstrap, a aplicação acabou indo naturalmente para o lado do design responsivo, se ajustando a diferentes tamanhos de tela.

![Apresentação original do UdiBus em diferentes dispositivos](05-design-responsivo.png)

Isso aumentava a complexidade porque a mesma página precisava funcionar em telas diferentes e em conexões móveis 3G, que já eram uma experiência espiritual.

Eu até incentivava os usuários a adicionar o UdiBus à tela inicial do smartphone ou tablet. Testei no Chrome, Firefox, Opera e até no Dolphin, um navegador para smartphones da época.

E sim, teve a parte de “err... desculpa, Internet Explorer”. 😅

![Mensagem de navegador não suportado no Internet Explorer](06-internet-explorer.png)

## OndeBus 3 — De Uberlândia para Porto Velho

Por volta de 2013, voltei para Porto Velho. Eu tinha um projeto que queria continuar desenvolvendo, mas o nome UdiBus estava ligado a Uberlândia. E agora eu precisava que ele atendesse Porto Velho também.

Foi daí que surgiu o **OndeBus**, que já era a terceira versão do projeto.

A mudança não foi só de nome. A aplicação passou a ter uma estrutura para atender várias cidades. Junto com isso, troquei o CakePHP pelo Laravel, que na época estava na série 4. O código que guardei dessa versão usa Laravel 4.2 e tem migrações do projeto datadas de setembro de 2013.

O painel administrativo ficou mais elaborado, com cadastros de cidades, linhas, rotas, pontos e veículos. Continuei usando PostgreSQL com PostGIS e OpenLayers, mas na interface já apareceram AngularJS, Bootstrap 3, Bower e Grunt.

Lembra daquela anotação de 2012, sobre um dia chegar aos frameworks JavaScript? Pois é.

O OndeBus também foi virando uma espécie de **playground**. Era um projeto meu, então eu tinha liberdade de experimentar as tecnologias que quisesse, mudar a arquitetura e, eventualmente, reescrever partes que já estavam funcionando só porque queria aprender outra maneira de fazer.

## OndeBus 4 — Agora, mobile first

Na quarta versão, que tem registros de 2015 e 2016, resolvi mudar a abordagem. Em vez de ter uma aplicação Web e tentar adaptá-la para o celular, a ideia era pensar primeiro nos dispositivos móveis.

Separei o projeto em três partes:

- **OndeBus API:** uma API desenvolvida em Lumen para disponibilizar cidades, linhas, pontos e itinerários, além de receber posições dos veículos.
- **OndeBus Mobile:** um aplicativo híbrido desenvolvido com Ionic, AngularJS e Apache Cordova, com mapas, consulta de linhas e pontos, favoritos e geolocalização.
- **OndeBus Tracker:** outro aplicativo, também com Ionic e Cordova, pensado para acompanhar a posição de um ônibus e enviar coordenadas para a API, inclusive com suporte à coleta de localização em segundo plano.

Aquela ideia do UdiBus 2, de mostrar onde estavam os ônibus, tinha voltado de outra forma. Se eu não tinha acesso às informações de GPS dos veículos, podia pelo menos experimentar uma maneira própria de coletar esses dados.

Cheguei a desenvolver os aplicativos e a estrutura da API, mas não publiquei o OndeBus Mobile na Google Play e também não cheguei a testar o Tracker dentro de um ônibus.

Mesmo assim, foi mais uma oportunidade de aprender. Dessa vez, sobre APIs, aplicativos híbridos, geolocalização e as possibilidades de separar o backend dos aplicativos que o consumiam.

## OndeBus 5 — Mais um recomeço

Alguns anos depois, resolvi mexer no projeto novamente. Nos arquivos da quinta versão há registros de 2022, com mudanças que continuaram nos anos seguintes.

Dessa vez voltei para uma aplicação Web, com uma stack bem diferente da primeira: Laravel (na última versão do código, Laravel 12), Vue 3, Vite, Tailwind CSS, DaisyUI e Leaflet. O PostgreSQL com PostGIS continuava lá, como desde o começo.

O modelo de dados de transporte também evoluiu. Além de linhas, pontos e itinerários, passei a trabalhar com variantes de itinerários, sequências de paradas, viagens, horários e calendários de operação. O código já incluía consulta de próximas partidas programadas, busca e favoritos.

Outra coisa interessante foi desenvolver ferramentas para importar paradas do OpenStreetMap. Não era uma solução automática para cadastrar todos os itinerários, mas já ajudava em parte daquele trabalho que tanto me incomodava em 2012.

A quinta versão acabou ficando pelo caminho por falta de tempo. Em algum momento também deixei de renovar o domínio. O projeto tinha crescido bastante e, como tantos projetos pessoais, foi perdendo espaço na rotina.

## O que ficou dessa experiência

O OndeBus nunca foi só sobre ônibus. Foi também um dos projetos em que mais tive liberdade para experimentar tecnologias, aprender coisas novas e mudar de ideia.

Foram cinco versões, duas com o nome UdiBus e três com o nome OndeBus. De CakePHP a Laravel, de jQuery a AngularJS e Vue, de uma aplicação Web a aplicativos móveis com uma API própria e depois de volta à Web.

E no meio de tudo isso, os mapas. Pontos, linhas, camadas, dados geoespaciais e a tentativa de transformar um monte de informação espalhada em alguma coisa útil.

Nem todas as versões chegaram aonde eu queria. Algumas foram abandonadas, outras reescritas e várias ideias ficaram pelo caminho. Mas nunca considerei esse tempo perdido.

OndeBus é daqueles projetos que ficam em algum canto da cabeça. O código pode envelhecer, as tecnologias podem mudar e os domínios podem expirar, mas a dúvida que deu origem a tudo continua sendo interessante:

Quais linhas passam nesse ponto aqui?
