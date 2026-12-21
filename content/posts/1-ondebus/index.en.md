---
title: "OndeBus — Between Buses, Maps, and Code"
slug: ondebus
date: 2026-12-14
description: "The story of UdiBus and OndeBus: five versions of an independent public transportation project that began in Uberlândia in 2012 and became my laboratory for software development and geospatial technologies."
draft: false
images: ["/posts/ondebus/05-design-responsivo.png"]
thumbnail: "/posts/ondebus/05-design-responsivo.png"
cover:
  image: "05-design-responsivo.png"
  alt: "UdiBus on a computer, tablet, and smartphone in 2012"
  relative: true
  hiddenInList: false
  hiddenInSingle: true
categories: ["Development"]
tags: ["php", "geo", "laravel", "cakephp", "postgresql", "postgis", "openlayers", "maps", "transportation"]
---

OndeBus came later. Before it, there was **UdiBus**.

And before UdiBus existed as a project, it existed as one of those nagging questions that comes out of nowhere and refuses to go away:

> Which bus routes stop here?

I found a document I started writing on June 24, 2012, with some notes on the development of UdiBus. Revisiting that material, along with the code from subsequent versions, is almost like traveling back in time. You can see how the project changed, and how I changed as a programmer along the way.

<!--more-->

## UdiBus — Uberlândia, 2012

In late March 2012, I had started working as a PHP programmer at a web development company in Uberlândia, Minas Gerais, Brazil.

Every day followed the same routine: take a bus to the central bus terminal, then another one to work. About **40 minutes** on average.

A few days later, I found out that if I walked about ten extra minutes to another stop, I would get there much faster.

I tried it. It worked.

My commute dropped to around **20 minutes**, the buses were less crowded, and I even had more time to read my book on TDD (Test-Driven Development). At the time, I thought I was being very disciplined. 😄

On the way to this new stop, I walked past several other bus stops, but I had no idea which routes served them. Day after day, the same question came back.

![Map of Uberlândia showing the route I knew](/posts/ondebus/01-primeiro-trajeto.png)

*That was the only route I knew...*

The idea for UdiBus was born: a web application that would show Uberlândia's bus routes and stops on a map. It was an independent project, with no ties to the municipal government or public transportation companies. The address advertised at the time was `udibus.com.br/app`.

## UdiBus 1 — The first map

My new employer had not really assigned me much work yet, so I started looking into mapping APIs.

The first thing I looked at was the Google Maps API, but I did not find what I needed for the idea I had at the time. Then I stumbled across **OpenLayers**, managed to draw things on the map, and thought: hey, I can do this!

I got home and started working more on the idea. After a month at the company and a bad experience, I decided to leave and dedicate myself to the project.

Yes, that was a little crazy. (But it was fun.)

I had recently taken a basic **CakePHP** course, so that's what I used. The database was **PostgreSQL with PostGIS**, to store points and lines. OpenLayers for the map. Twitter Bootstrap for the layout (that's what I called Bootstrap back then).

In the meantime, I learned a lot of JavaScript. Before that, I stuck to basic jQuery and thought I had mastered the world. Then I started playing around with templates and code organization, and even used HandlebarsJS.

In my 2012 document, I wrote that one day I wanted to get into JavaScript frameworks. That part would change quite a bit later on.

## UdiBus 2 — Rewrite everything, it'll work this time

When I decided to take UdiBus seriously, I reviewed and rewrote the project to follow CakePHP's conventions more closely.

The ambition for the second version was to show the exact locations of buses on the map, too. At the time, I had already read about the use of GPS on Uberlândia's public buses. There was just one minor detail: I had no access to the vehicles' location information.

In other words, it was possible... when you had the data.

## The tedious work: drawing routes and stops

According to my notes from that time, roughly a quarter of UdiBus's development time went into something that was not programming: **populating the map**.

A route was about 18 km long on average. Drawing it and adding the stops along the way easily took an hour, assuming I did not open another browser tab just to take a breather (which was practically impossible).

Besides taking a long time, it was difficult. I often had to decipher the reference map in a PDF and rely on the street names written in the document.

![UdiBus dashboard alongside the reference map while entering routes](/posts/ondebus/02-cadastro-rotas.png)

*Tedious, difficult, time-consuming — it took a lot of motivation... I was starting to see faces in the routes @_@*

After a painful week of entering routes and stops, I stopped and went back to programming. This time, to improve the data entry tools. I implemented a way to correct a route without having to redraw the whole thing, along with a few other changes to speed up the process.

![UdiBus itinerary editor](/posts/ondebus/03-editor-rotas.png)

*Aha! Now I can edit routes instead of redrawing them! :D*

When a route was long and had alternative paths, I would usually split it into two or more. After entering the itineraries, I associated the stops with the corresponding bus route and checked the result against the PDF.

![Checking the recorded itinerary against the PDF map](/posts/ondebus/04-conferencia-pdf.png)

*After entering everything, check that it matches the PDF.*

There was no point in having a perfectly functioning application if it had no data to show. And obtaining that data turned out to be more work than I had imagined when I started.

## The mobile version that almost happened, and the responsive one that did

Initially, I thought about building a dedicated mobile version using jQuery Mobile, but I would only do that after finishing the admin dashboard. And the dashboard became a bottomless pit.

Since I was already using Bootstrap, the application naturally moved toward responsive design, adjusting to different screen sizes.

![Original presentation of UdiBus on different devices](/posts/ondebus/05-design-responsivo.png)

This added complexity because the same page needed to work on different screens and on mobile 3G connections, which were already a spiritual experience.

I even encouraged users to add UdiBus to their smartphone or tablet home screen. I tested it on Chrome, Firefox, Opera, and even Dolphin, a smartphone browser of the time.

And yes, there was the whole "err... sorry, Internet Explorer" part. 😅

![Unsupported browser message in Internet Explorer](/posts/ondebus/06-internet-explorer.png)

## OndeBus 3 — From Uberlândia to Porto Velho

Around 2013, I returned to Porto Velho. I had a project I wanted to keep developing, but the name UdiBus was tied to Uberlândia. Now I needed it to serve Porto Velho as well.

That's how **OndeBus** came about, already the third version of the project.

It was more than just a name change. The application gained a structure to support multiple cities. At the same time, I switched from CakePHP to Laravel, which was in its 4.x series at the time. The code I kept from this version uses Laravel 4.2 and includes project migrations dated September 2013.

The admin dashboard became more elaborate, with records for cities, bus routes, itineraries, stops, and vehicles. I kept using PostgreSQL with PostGIS and OpenLayers, but the interface now featured AngularJS, Bootstrap 3, Bower, and Grunt.

Remember that note from 2012 about getting into JavaScript frameworks one day? Well, there it was.

OndeBus also became something of a **playground**. It was my project, so I was free to experiment with whatever technologies I wanted, change the architecture, and occasionally rewrite things that were already working just because I wanted to learn another way of doing them.

## OndeBus 4 — Now, mobile first

For the fourth version, which has records from 2015 and 2016, I decided to change my approach. Rather than building a web application and trying to adapt it for phones, the idea was to think about mobile devices first.

I split the project into three parts:

- **OndeBus API:** an API built with Lumen to provide cities, bus routes, stops, and itineraries, as well as receive vehicle positions.
- **OndeBus Mobile:** a hybrid app developed with Ionic, AngularJS, and Apache Cordova, featuring maps, route and stop lookup, favorites, and geolocation.
- **OndeBus Tracker:** another app, also built with Ionic and Cordova, designed to track the position of a bus and send coordinates to the API, including support for collecting location data in the background.

That idea from UdiBus 2, showing where the buses were, had returned in a different form. If I did not have access to the vehicles' GPS information, I could at least experiment with collecting that data myself.

I did develop the apps and the API structure, but I never published OndeBus Mobile on Google Play or got around to testing the Tracker on a bus.

Even so, it was another opportunity to learn. This time, about APIs, hybrid apps, geolocation, and the possibilities of separating the backend from the applications that consumed it.

## OndeBus 5 — Another fresh start

A few years later, I decided to work on the project again. The files for the fifth version include records from 2022, with changes continuing in the following years.

This time I went back to a web application, with a very different stack from the first one: Laravel (Laravel 12 in the latest version of the code), Vue 3, Vite, Tailwind CSS, DaisyUI, and Leaflet. PostgreSQL with PostGIS was still there, just as it had been from the start.

The transportation data model had evolved as well. In addition to bus routes, stops, and itineraries, I started working with itinerary variants, stop sequences, trips, schedules, and service calendars. The code already included upcoming scheduled departure lookup, search, and favorites.

Another interesting part was developing tools to import stops from OpenStreetMap. It was not an automated solution for entering every itinerary, but it helped with some of the work that had bothered me so much in 2012.

The fifth version ended up falling by the wayside because of a lack of time. At some point I also stopped renewing the domain. The project had grown quite a bit and, like so many personal projects, gradually lost its place in my daily routine.

## What stayed with me

OndeBus was never just about buses. It was also one of the projects where I had the most freedom to experiment with technologies, learn new things, and change my mind.

There were five versions, two named UdiBus and three named OndeBus. From CakePHP to Laravel, from jQuery to AngularJS and Vue, from a web application to mobile apps with their own API, and then back to the web.

And throughout it all, the maps. Points, lines, layers, geospatial data, and the attempt to turn a lot of scattered information into something useful.

Not every version reached the point I wanted. Some were abandoned, others rewritten, and several ideas fell by the wayside. But I never considered that time wasted.

OndeBus is one of those projects that stays somewhere in the back of your mind. Code can grow old, technologies can change, and domains can expire, but the question that started it all is still interesting:

Which bus routes stop here?
