---
title: "Civil liberties, 2015 to 2025"
summary: "I looked at how many countries moved clearly up or down on V-Dem's civil liberties index over ten years, once the uncertainty in each score is counted."
group: "Conflict, displacement and aid"
kind: "Data analysis"
status: "done"
date: "2026-12-14"
period: {"label": "Covers", "value": "2015 and 2025", "short": "2015–2025"}
updated: "December 2026"
downloaded: "2026-12-14"
code: ["civil-liberties", "civil-liberties-ranks"]
order: 6
see: ["sudan-conflict"]
plates: 4
sources: ["V-Dem dataset v16"]
licence: "Plates and derived figures CC BY-SA 4.0"
stats: [{"k": "countries and territories", "v": "179"}, {"k": "clearly fell", "v": "42"}, {"k": "clearly rose", "v": "12"}, {"k": "ranges overlap", "v": "125"}]
facts: [{"k":"Measure","v":"Expert-based index from 0 to 1 (most rights), with a range for each score"}]
---

I compared 179 countries and territories on V-Dem's civil liberties index in 2015 and 2025. Big falls are far more common than big rises. In 42 of them the score clearly fell. In 12 it clearly rose. For the other 125 the two years are too close to call.

## What the index measures

V-Dem is a research project based at the University of Gothenburg. It builds the index from assessments by country experts.<sup><a href="#s3">3</a></sup> It covers freedom from government torture, political killings and forced labour, property rights, and freedom of movement, religion, expression and association. It runs from 0 to 1, where 1 means the most rights.

## What "clearly" means

Experts do not agree exactly, so V-Dem gives each score a range as well as a single value. The range covers about 68% of the probable values. I call a fall clear when the whole 2025 range sits below the whole 2015 range, and a rise clear when it sits above. This is a cautious way to read the ranges. V-Dem's codebook says the uncertainty tells you how far you can be certain that a change in a score is an actual change.<sup><a href="#s2">2</a></sup>

## How many moved

<figure class="plate" id="plate-1">
<p class="plate-label"><span>Countries by change in civil liberties, 2015 to 2025</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/civil-liberties/plate-1-narrow.svg" width="320" height="291" /><img src="/work/civil-liberties/plate-1.svg" alt="Unit chart of 179 squares: 42 countries and territories clearly fell, 125 have overlapping ranges and 12 clearly rose." width="520" height="291" /></picture></div>
<figcaption>One square is one country or territory. Compare the first and last groups: clear falls outnumber clear rises.</figcaption>
<p class="source">Source: <a href="https://v-dem.net/data/the-v-dem-dataset/">V-Dem dataset v16</a>, Licence: <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Code: analysis/civil-liberties/.</p>
</figure>

Without the ranges the picture is looser. The single value was lower in 2025 in 126 places, higher in 51 and unchanged in 2. The median change was -0.025. A plain cut at 0.10 would count 36 falls and 12 rises.

## Where it fell most

<figure class="plate" id="plate-2">
<p class="plate-label"><span>The 12 largest clear falls</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/civil-liberties/plate-2-narrow.svg" width="320" height="548" /><img src="/work/civil-liberties/plate-2.svg" alt="The 12 largest clear falls, each with its 2015 and 2025 values and ranges. Nicaragua falls furthest, followed by Afghanistan, Burkina Faso, Belarus and Myanmar." width="520" height="548" /></picture></div>
<figcaption>The open circle is 2015 and the filled one 2025. The line through each is its range.</figcaption>
<p class="source">Source: <a href="https://v-dem.net/data/the-v-dem-dataset/">V-Dem dataset v16</a>, Licence: <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Code: analysis/civil-liberties/.</p>
</figure>

Nicaragua fell the most, from 0.676 to 0.077. The Gambia rose the most, from 0.327 to 0.880. The 12 clear rises, from largest to smallest, are the Gambia, Syria, Uzbekistan, the Maldives, Bangladesh, Angola, Somalia, Lesotho, Malaysia, Seychelles, Thailand and Burundi.

## The whole spread

<figure class="plate" id="plate-3">
<p class="plate-label"><span>Distribution of change, 2015 to 2025</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/civil-liberties/plate-3-narrow.svg" width="320" height="292" /><img src="/work/civil-liberties/plate-3.svg" alt="Dot strip of the change in the index for 179 countries and territories. Most dots sit close to zero; the tail of falls is larger than the tail of rises." width="520" height="238" /></picture></div>
<figcaption>One dot per country or territory, coloured by whether its ranges overlap.</figcaption>
<p class="source">Source: <a href="https://v-dem.net/data/the-v-dem-dataset/">V-Dem dataset v16</a>, Licence: <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Code: analysis/civil-liberties/.</p>
</figure>

## Why I don't publish a league table

<figure class="plate" id="plate-4">
<p class="plate-label"><span>The ranks each country could hold, 2025</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px)" srcset="/work/civil-liberties/ranks-narrow.svg" width="320" height="426" /><img src="/work/civil-liberties/ranks.svg" alt="For twenty countries, a bar from the best to the worst rank the uncertainty allows. Most bars are wide, especially near the top and middle." width="600" height="486" /></picture></div>
<figcaption>Every ninth country in order of score. The dot is its place by the middle estimate.</figcaption>
<p class="source">Source: V-Dem v16, civil liberties index. Code: analysis/civil-liberties-ranks/.</p>
</figure>

A rank looks exact. I worked out the best and worst place each of the 179 countries could hold, counting another country as above or below only when their 68% ranges do not overlap. The middle country's range covers 34 places. Only 6 countries are pinned within 10 places, and 58 have a range wider than 50. Estonia could be anywhere from 1 to 20.

## What this adds up to

Of 179 countries and territories, 42 clearly fell between 2015 and 2025 and 12 clearly rose. For the other 125 the ranges overlap, so this test can't tell whether anything changed.

**The evidence supports**

- Clear falls outnumber clear rises, 42 to 12.
- The largest moves were Nicaragua, down from 0.676 to 0.077, and the Gambia, up from 0.327 to 0.880.
- The single values alone would show a looser picture, with 126 lower and 51 higher.
- Rank tables overstate precision. The middle country's possible rank covers 34 places, only 6 countries are pinned within 10, and 58 have a range wider than 50.

**It does not support**

- Why any score changed. The index is a set of expert judgements combined by a statistical model, and it doesn't measure events directly.
- "No change" for overlapping ranges. They mean this test can't tell.
- Movement within the decade, since I compare only the two end years. A country that fell and recovered in between may show no change.
- A league table. A 68% range is a fairly loose bar, and a stricter one would call fewer changes clear.

**What I would do with it**

- Report a change together with its range.
- Avoid ranking countries.
- Use the per-country file for any one country.

## Method notes

- Data: `v2x_civlib` with its lower and upper bounds, from V-Dem's own R package file.
- A country or territory is kept when both years have a value.
- Change is the 2025 value minus the 2015 value, rounded to three decimals.
- [The change for every country and territory](/work/civil-liberties/changes.json) (JSON, CC BY-SA 4.0). It is the file to use for any one country.

## Sources

1. <span id="s1"></span>V-Dem Institute, [The V-Dem Dataset](https://v-dem.net/data/the-v-dem-dataset/), version 16, accessed 2026-12-14 through [the data file in V-Dem's R package](https://github.com/vdeminstitute/vdemdata). V-Dem publishes the dataset under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes: this page compares 2015 with 2025 and classes each change by its ranges.
2. <span id="s2"></span>V-Dem Institute, [Codebook v16](https://v-dem.net/documents/70/codebook_v16.pdf), accessed 2026-12-15. The passage on uncertainty and change is on page 27, under the explanatory notes. The definition of the 68 percent interval is on page 31.
3. <span id="s3"></span>V-Dem Institute, [Methodology of the V-Dem project](https://www.v-dem.net/about/v-dem-project/methodology/), accessed 2026-12-14.
