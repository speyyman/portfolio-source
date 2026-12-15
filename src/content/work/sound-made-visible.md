---
title: "Sound, made visible"
summary: "I computed the patterns sand makes on a simulated steel plate, then made a film and a plate you can drive."
group: "Things I built"
kind: "Simulation"
status: "done"
see: ["plate"]
date: "2026-10-24"
period: {"label": "Built", "value": "October to November 2026", "short": "2026"}
updated: "December 2026"
order: 3
sources: ["Leissa 1969","Ritz 1909","Narita 2022","Waller 1939","Faraday 1831","Rayleigh 1894"]
links: [{"label":"Source and tests","href":"https://github.com/speyyman/chladni"}]
facts: [{"k":"Status","v":"Live, and open source"},{"k":"Role","v":"Design and build"},{"k":"Built with","v":"TypeScript, Canvas, the chladni library"}]
tool: {"label":"Open the plate","href":"https://speyyman.github.io/chladni/"}
image: "/media/sound-made-visible/sound-made-visible-1920x1080-poster.webp"
imageAlt: "Sound, made visible poster"
video: true
tags: ["Simulation","Film","Essay"]
---

Sound, made visible is a simulation, a short film and an essay about Chladni figures, the patterns sand makes on a metal plate when it vibrates. The plate is simulated: a 24 cm square of 1 mm steel and then a disc, shaken at one frequency at a time, with 14,000 grains of sand that settle where the plate stays still.

I wanted the figures to come from the physics. Most pictures of them use a shortcut formula. The square plate with free edges has no exact formula, so my code solves it with the Ritz method in your browser. Its first six frequency parameters agree with Narita’s 2022 tables to five significant figures. The disc uses its exact solution, checked against Leissa’s tables.

The same code draws the live figures on this page, renders the film frame by frame and runs a standalone tool. There you can drive the plate yourself, with more controls and an optional tone. The library, its tests against the published tables and the film script are all open. The film and the essay are below.
