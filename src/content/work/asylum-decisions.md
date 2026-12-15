---
title: "Asylum decisions for Afghans and Sudanese"
summary: "Protection rates at first decision in each country that decided claims from Afghanistan and Sudan, from UNHCR's records. Caseloads differ, so the rates are not a test of fairness."
group: "Conflict, displacement and aid"
kind: "Data analysis"
status: "done"
date: "2026-12-14"
period: {"label": "Covers", "value": "decisions from 2019 to 2025", "short": "2019–2025"}
updated: "December 2026"
downloaded: "2026-12-14"
code: ["asylum-decisions"]
order: 5
plates: 2
sources: ["UNHCR Refugee Population Statistics Database, asylum decisions"]
licence: "Data: CC BY 4.0, UNHCR. No endorsement by UNHCR is implied."
stats: [{"k": "of Afghan first decisions granted protection, Germany, 2025", "v": "65.8%"}, {"k": "of the same, United Kingdom, 2025", "v": "38.3%"}, {"k": "of the same, Greece, 2025", "v": "97.4%"}]
facts: [{"k":"Unit","v":"Persons, first decision only"}]
---

Two people can flee the same country and ask for protection for the same kind of reason. What happens next depends a lot on where they ask. I wanted to see how large that gap is, and whether it moved. I use first-instance decisions only, counted in persons.<sup><a href="#s1">1</a></sup>

## 2025 at first decision

<figure class="plate" id="plate-1">
<p class="plate-label"><span>Protection rate at first decision in 2025</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px)" srcset="/work/asylum-decisions/latest-narrow.svg" width="320" height="480" /><img src="/work/asylum-decisions/latest.svg" alt="Bars of the share of first decisions granting protection in 2025, by host country, for people from Afghanistan and from Sudan. Afghan rates run from 38.3 percent in the United Kingdom to 100 percent in Pakistan. Sudanese rates run from 55.8 percent in France to 99.7 percent in Egypt." width="560" height="480" /></picture></div>
<figcaption>Gold is refugee status. Green is another kind of protection. Countries with at least 1,000 decisions.</figcaption>
<p class="source">Source: UNHCR Refugee Population Statistics Database. Licence: CC BY 4.0. Code: analysis/asylum-decisions/.</p>
</figure>

For people from Afghanistan, the United Kingdom granted protection in 38.3% of first decisions. Germany granted it in 65.8%, France in 70.6%, Switzerland in 94.8% and Greece in 97.4%.

For people from Sudan, France granted it in 55.8%. The United Kingdom was at 94.7%, Greece at 96.6% and Egypt at 99.7%.

The kind of protection differs too. Switzerland protected 94.8% of Afghans and gave refugee status to 57.1%. France protected 55.8% of Sudanese and gave refugee status to 23.3%.

First-instance decisions are not the whole record. UNHCR's file also lists 29,163 Afghans recognised in Germany in 2025 at another level, repeat or reopened applications.<sup><a href="#s3">3</a></sup> I leave them out of the rates.

## How the Afghan rates moved

<figure class="plate" id="plate-2">
<p class="plate-label"><span>Protection rate for people from Afghanistan, by year</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px)" srcset="/work/asylum-decisions/trend-narrow.svg" width="320" height="450" /><img src="/work/asylum-decisions/trend.svg" alt="Six small line charts of the yearly protection rate for Afghans from 2019 to 2025. Germany and the United Kingdom fall sharply after 2023. Greece and Switzerland stay high. Belgium stays low." width="600" height="300" /></picture></div>
<figcaption>The six countries that decided the most Afghan cases in 2025. The upright line marks 2021.</figcaption>
<p class="source">Source: as above. Code: analysis/asylum-decisions/.</p>
</figure>

The government changed in August 2021. After that, rates rose in most of these places. Germany went from 72.0% in 2021 to 99.5% in 2022.

Germany and the United Kingdom both fell after a peak. Germany went from 99.5% in 2022 to 93.0% in 2024 and 65.8% in 2025. The United Kingdom went from 99.1% in 2023 to 59.0% in 2024 and 38.3% in 2025. The United Kingdom's fall was larger. From 2022 France stayed between 67.7% and 70.6%. Belgium stayed low, at 44.1% in 2025.

## What this adds up to

At first instance in 2025, the share of Afghans granted protection ranged from 38.3% in the United Kingdom to 100% in Pakistan, among countries that decided at least 1,000 cases. For Sudanese it ranged from 55.8% in France to 99.7% in Egypt. The rates say where decisions differ. They don't say why.

**The evidence supports**

- Where a claim is decided goes with very different first-instance outcomes.
- Two large deciders fell after a peak. Germany went from 99.5% to 65.8% and the United Kingdom from 99.1% to 38.3%.
- The form of protection differs. Switzerland protected 94.8% of Afghans and gave refugee status to 57.1%.

**It does not support**

- That the same person would be refused in one country and accepted in another. The rates don't control for age, family, route or backlog.
- Whether any decision was right. Each case turns on its own facts.
- Final outcomes, since appeals and other levels are excluded. Germany's 29,163 Afghans recognised at another level in 2025 show how much that can leave out.
- Closed cases, which the rate leaves out and which are many in some places.
- Equal systems, since some rates come from UNHCR's own decisions and others from governments.

**What I would do with it**

- Compare the same level and year.
- Say "first instance, persons" when I quote a rate.
- Look at appeal and repeat-application levels before judging a country's outcomes.

## Method notes

- I keep first-instance decisions counted in persons.
- The protection rate is refugee status plus other protection, divided by those two plus rejections.
- A country is shown when it decided at least 1,000 cases from that origin that year.
- With this many decisions, the statistical uncertainty on each rate is small. `out/rates.json` holds a 95% Wilson interval for each one.

## Sources

1. <span id="s1"></span>UNHCR, [Refugee Population Statistics Database](https://www.unhcr.org/refugee-statistics/), asylum decisions, accessed 2026-12-14.
2. <span id="s2"></span>UNHCR, [terms of use for datasets](https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets), accessed 2026-12-14.
3. <span id="s3"></span>UNHCR, [Refugee Data Finder: data content](https://www.unhcr.org/refugee-statistics/methodology/data-content), which defines the stages of procedure (FI first instance, RA repeat or reopened applications, JR judicial review), accessed 2026-12-15.
