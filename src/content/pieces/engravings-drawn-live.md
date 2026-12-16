---
title: "Engravings, drawn live"
lede: "I drew a fern, a sunflower and the moon from their rules, one step at a time. The film is one minute and forty-six seconds, silent, with captions."
description: "A short silent film that draws a fern from four rules and a dice, a sunflower from one angle, and the moon from one rule for light, step by step, in three-tone engraving."
kind: "film"
project: "plate"
date: "2026-10-23"
meta: [{"k":"Film","v":"23 October 2026"},{"k":"Length","v":"1 min 46 s, silent"}]
video: {"webm":"/media/engravings-drawn-live/engravings-drawn-live-1920x1080.webm","mp4":"/media/engravings-drawn-live/engravings-drawn-live-1920x1080.mp4","vertical":"/media/engravings-drawn-live/engravings-drawn-live-1080x1920.mp4","poster":"/media/engravings-drawn-live/engravings-drawn-live-1920x1080-poster.webp","captions":"/media/engravings-drawn-live/engravings-drawn-live.en.vtt","width":1920,"height":1080,"duration":106}
---

### What you are watching

The film shows three plates. Each one is drawn by a program from a few rules, and you watch while the rule runs.

The fern is Barnsley’s: four affine maps and a loaded dice. The film plots the first points one at a time, with the chosen map lit in the readout, then speeds up until 334,176 points have landed and the fern is there.

The sunflower is Vogel’s model: each seed turns 137.508 degrees from the last and steps out a little. The first seeds go down one by one, then the rest, 619 in all. Then the angle changes to 135 degrees, which makes eight straight rows, and to 137, which tears the head into arms, before going back.

The moon is engraved row by row under full light. Then the light turns to where it was at midnight UTC on 23 October 2026, about 139 degrees from the sun, 88% lit, waxing gibbous. I draw the dark side faint so the face stays readable. The seas are placed by hand and the craters at random. The light is the only part that follows a rule, and the film says so.

### How it was made

I draw every frame in a browser running without a window, using plate-engine, the code that drew the plates on the first version of this site. Each frame is reduced to three tones of ink. A script renders the frames one at a time, at 30 per second, and hands them to FFmpeg, which encodes this version, a WebM for the page and a vertical cut. Nothing is filmed and nothing is drawn by hand.

The render is deterministic. The script records a fingerprint of every frame (a SHA-256 hash). Its end-to-end test renders two stretches from the middle of the film twice and checks every frame comes out byte for byte the same, and, when a full render is present, that the stretches match it frame for frame. The finished fern and sunflower are tested cell for cell against plate-engine’s own plates.

The film is silent. The captions are part of the picture and are also in the captions track, from the same script.

[Render script and source](https://github.com/speyyman/engravings-film)

### Credits

Type: Big Shoulders Display and Geist Mono, both under the SIL Open Font License. No music, no images, no footage: everything on screen is computed.
