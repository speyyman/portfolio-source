---
title: "Plate image engine"
summary: "A small engine I built that draws images from code in your browser. It drew the images on an earlier version of this site."
group: "Things I built"
kind: "Tool"
status: "done"
see: ["sound-made-visible"]
date: "2026-10-22"
period: {"label": "Built", "value": "October 2026", "short": "2026"}
updated: "December 2026"
order: 2
sources: []
links: [{"label":"Source code","href":"https://github.com/speyyman/plate-engine"},{"label":"npm package","href":"https://www.npmjs.com/package/plate-engine"},{"label":"API docs","href":"https://speyyman.github.io/plate-engine/docs/"}]
facts: [{"k":"Status","v":"Live as Plate Studio, and open source"},{"k":"Role","v":"Design and build"},{"k":"Built with","v":"TypeScript, Canvas, WebGL, React"}]
tool: {"label":"Launch tool","href":"/lab/plate-studio/"}
image: "/media/engravings-drawn-live/engravings-drawn-live-1920x1080-poster.webp"
imageAlt: "Plate poster"
video: true
tags: ["Tool","Library","Film"]
---

Plate is a small engine I built, and it drew every image on the first version of this site. Each picture, from the sunflower to the moon, was a short program running in the browser. The result was then reduced to three tones of ink, a technique called dithering, so it looked like a printed engraving.

This site no longer uses it. I keep the page because the engine, the studio and the film are still live and open.

I wanted that site to look printed rather than built from a template, without making visitors download heavy images. It also had to stay quick on a phone.

Each plate is a generator with a simple rule behind it. One places seeds at the golden angle, one grows a fern from four rules, one branches a tree, and one draws the moon in tonight’s phase. Plates are built one at a time and the dithering runs on the graphics card, so the page didn't stall while it loaded. Using one three-tone palette is what made such different subjects feel like a set.

Because the art is code rather than pictures, the whole site stayed small, and adding a new plate took me about an afternoon. The engine is now its own library, plate-engine, published on npm with no dependencies. Its tests check that it still draws that site’s plates exactly. Plate Studio puts it in a browser tab, where you can choose a generator or drop in a picture, pick a dither and a palette, and download the result. Your picture never leaves your device.

I designed and built the engine and the site that first used it. Sticking to three tones did more for the look than any single drawing. Below, a short film shows three plates being drawn step by step, and [Four rules and a fern](/writing/four-rules-and-a-fern/) explains the rules behind them.
