---
title: "Sudan: war, displacement and aid"
summary: "What has been recorded about violence in Sudan, how far first death counts move, how many people are displaced, and how much of the aid appeal was funded."
group: "Conflict, displacement and aid"
kind: "Data analysis"
status: "done"
date: "2026-12-14"
period: {"label": "Covers", "value": "1989 to 2025, with 2026 preliminary", "short": "1989–2026"}
downloaded: "2026-12-14"
code: ["sudan-conflict", "sudan-conflict-months", "conflict-dataset-essay", "conflict-revisions", "displacement", "sudan-funding", "sudan-funding-flows", "appeals-per-person"]
order: 1
see: ["asylum-decisions", "civil-liberties"]
plates: 16
sources: ["UCDP GED 26.1", "UCDP Candidate Events", "UNHCR Refugee Population Statistics Database", "OCHA Financial Tracking Service", "OCHA Humanitarian Programme Cycle data"]
licence: "Data: CC BY 4.0. Figures and derived data CC BY 4.0"
stats: [{"k": "deaths recorded since 15 April 2023, best estimate", "v": "96,993"}, {"k": "low to high", "v": "41,574–119,978"}, {"k": "displaced at the end of 2025", "v": "12,900,343"}, {"k": "reported against the 2025 plan", "v": "$1.66 of $4.16 billion"}]
facts: [{"k":"Units","v":"Recorded events, people at year end, and US dollars reported"}]
---

I put this together to understand the war in Sudan from the public record. It has four parts, and each uses its own source and its own unit, so I don't add them to one another.

- [Violence](#violence-recorded-in-sudan): what has been recorded, and how uncertain it is.
- [Death counts](#preliminary-and-final-death-counts): how far the first counts for 2025 moved, in Sudan and elsewhere.
- [Displacement](#displacement-from-sudan): how many people from Sudan were displaced at each year end.
- [Aid funding](#sudan-appeal-funding): what the appeals asked for and what was reported.

<!-- part:violence -->

## Violence recorded in Sudan

I put this together to understand what has been recorded about the war in Sudan. I used the Uppsala Conflict Data Program (UCDP), which logs violent events one at a time.<sup><a href="#s1">1</a></sup> From 15 April 2023 to the end of 2025, it records 1,801 events of organised violence in Sudan.

Its best estimate is 96,993 deaths, but I'd be careful with that number. Adding up the low estimates gives 41,574, and the high ones give 119,978. More than half of the best estimate comes from just two records.

### What the data counts

UCDP counts three types of organised violence. In **state-based** conflict at least one side is a government. **Non-state** conflict is between organised groups, and neither one is a government. **One-sided** violence is force used by a government or an organised group against civilians.

Each event carries three estimates of the dead. The best is the most reliable figure in the sources, the low is the most conservative, and the high is the highest reliable one (codebook, pp. 4 to 5).<sup><a href="#s3">3</a></sup> What counts as an event, and what the file leaves out, is covered in [Reading the data](#reading-the-data).

### Who is fighting

In these records, the war is mainly between the Government of Sudan and the Rapid Support Forces (RSF). UCDP also lists the Sudan Founding Alliance (SFA), a coalition led by the RSF.<sup><a href="#s5">5</a></sup> Most of the state-based fighting since April 2023 pits the government against one of these two. Most of the deaths recorded as violence against civilians are listed under the SFA, including the two large El Fasher records.

### Since 1989

<figure class="plate" id="figure-1">
<p class="plate-label"><span>Deaths in organised violence in Sudan, 1989-2025</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-conflict/plate-1-narrow.svg" width="320" height="490" /><img src="/work/sudan-conflict/plate-1.svg" alt="Bar chart of recorded deaths per year in Sudan from 1989 to 2025 with low to high lines, and an outlined preliminary bar for 2026. The largest bar is 2025. A small panel redraws 1989 to 2022 at a larger scale." width="520" height="330" /></picture></div>
<figcaption>One bar per year shows the best estimate, and the thin line runs from low to high. The outlined bar is preliminary data for January to October 2026. 2025 is far larger than any earlier year, so the inset redraws 1989 to 2022 at its own scale.</figcaption>
<p class="source">Source: UCDP GED 26.1 and Candidate Events. Licence: CC BY 4.0. Code: analysis/sudan-conflict/.</p>
</figure>

Across all the years, the records add up to 195,546 deaths, with a low of 138,482 and a high of 310,056. Before 2023 the highest year is 2004, with a best estimate of 9,712 (9,547 to 36,073). The years since are 14,770 (14,648 to 21,730) in 2023, 7,103 (6,090 to 7,465) in 2024 and 75,174 (20,890 to 90,837) in 2025.

The 2025 figures moved a great deal between the preliminary and the final data. The section on [preliminary and final death counts](#preliminary-and-final-death-counts) shows by how much.

UCDP has also published early candidate data for 2026.<sup><a href="#s2">2</a></sup> This preliminary series holds 520 events, with a best estimate of 4,959, a low of 4,796 and a high of 5,785. They will be revised, so I haven't added them to any total above.

### The war since April 2023

<figure class="plate" id="figure-2">
<p class="plate-label"><span>By type of violence since April 2023</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-conflict/plate-2-narrow.svg" width="320" height="253" /><img src="/work/sudan-conflict/plate-2.svg" alt="Unit chart, one square per thousand deaths. One-sided violence is the largest row, then state-based conflict, then non-state conflict." width="520" height="240" /></picture></div>
<figcaption>Each square is 1,000 deaths in the best estimate. A cut square is a remainder. The exact figure and range are printed on each row.</figcaption>
<p class="source">Source: UCDP GED 26.1. Licence: CC BY 4.0. Code: analysis/sudan-conflict/.</p>
</figure>

<div style="overflow-x:auto">

| Type | Events | Best | Low | High |
| --- | ---: | ---: | ---: | ---: |
| One-sided | 504 | 67,406 | 12,973 | 84,193 |
| State-based | 1,259 | 28,709 | 27,811 | 34,871 |
| Non-state | 38 | 878 | 790 | 914 |

</div>

One-sided violence has the largest best estimate, and by far the widest range. That comes down to two records for El Fasher district in North Darfur, both starting on 25 October 2025. Both are summary records, which means each one covers more than one separate incident.

- One runs from 25 October to 15 December 2025: best 32,505, low 0, high 47,505.
- One runs from 25 to 27 October 2025: best 24,173, low 3,173, high 24,173.

Together they hold 56,678 of the best-estimate deaths since April 2023, or 58.4%. Their combined range is 3,173 to 71,678. The other 1,799 records add up to 40,315, with a range of 38,401 to 48,300. So any single total for this period depends heavily on how you read those two records.

<figure class="plate" id="figure-3">
<p class="plate-label"><span>Where, since April 2023</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-conflict/plate-3-narrow.svg" width="320" height="346" /><img src="/work/sudan-conflict/plate-3.svg" alt="Horizontal bars of recorded deaths by state since April 2023, with low to high whiskers. North Darfur is far the largest at 70,106, then West Darfur at 10,782 and Khartoum at 3,273." width="520" height="346" /></picture></div>
<figcaption>The ten states with the highest best estimate, then records with no state, then all other states together. The line on each bar runs from low to high.</figcaption>
<p class="source">Source: UCDP GED 26.1. Licence: CC BY 4.0. Code: analysis/sudan-conflict/.</p>
</figure>

North Darfur holds 70,106 of the best estimate, which includes both El Fasher records. West Darfur has 10,782 and Khartoum 3,273. For 15 events no state is recorded.

### Where

<figure class="plate" id="figure-4">
<p class="plate-label"><span>Recorded event locations since April 2023</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-conflict/plate-4-narrow.svg" width="320" height="351" /><img src="/work/sudan-conflict/plate-4.svg" alt="Dots at the recorded locations of events in Sudan since April 2023, on an outline of Sudan with El Fasher, Khartoum and El Geneina labelled." width="520" height="577" /></picture></div>
<figcaption>One dot per recorded event, all the same size. This is not a map of deaths. Where only an area is known, the dot sits on a point that stands for the area. Boundaries are from Natural Earth (public domain) and are shown for orientation only. Each town is placed where UCDP puts its exact-precision events for that town. Three of the 1,801 dots fall just outside the outline, because recorded coordinates can sit on a border.</figcaption>
<p class="source">Source: UCDP GED 26.1. Licence: CC BY 4.0. Boundaries: Natural Earth.<sup><a href="#s7">7</a></sup> Code: analysis/sudan-conflict/.</p>
</figure>

### Month by month

<figure class="plate" id="figure-5">
<p class="plate-label"><span>Deaths by month since April 2023</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px)" srcset="/work/sudan-conflict/months-narrow.svg" width="320" height="226" /><img src="/work/sudan-conflict/months.svg" alt="Monthly deaths since April 2023. Most months are low compared with October 2025, which is far higher than any other." width="600" height="226" /></picture></div>
<figcaption>Best estimates by the month each record starts. Grey months are preliminary.</figcaption>
<p class="source">Source: UCDP GED 26.1 and Candidate Events, as above. Code: analysis/sudan-conflict-months/.</p>
</figure>

October 2025 holds 61,369 of the 96,993 deaths in the final data, or 63%. That is mostly the two El Fasher records, which are dated from that month. The next highest month is April 2023 with 7,545. The middle month has 757. An average over these months would describe none of them.

### How this compares with other counts

A team at the London School of Hygiene & Tropical Medicine estimated deaths in Khartoum State from 15 April 2023 to 4 June 2024.<sup><a href="#s6">6</a></sup> They compared separate lists of the dead and estimated how many appear on none of them. Over the same dates, here is what each source says.

| Count | Area | Deaths |
|---|---|---:|
| UCDP, events in this data | Khartoum State | 1,701 |
| Study estimate, deaths from injuries inflicted on purpose | Khartoum State | 26,024 (95% interval 12,570 to 58,704) |
| Study estimate, all causes | Khartoum State | 61,202 (95% interval 22,286 to 209,151) |
| UCDP, events in this data | All of Sudan | 16,626 |
| ACLED, as quoted by the study<sup><a href="#s6">6</a></sup> | All of Sudan | 20,178 |

These don't measure the same thing. UCDP and ACLED add up deaths that someone reported from a particular incident. The study estimates the deaths nobody listed too. The gap in Khartoum is why I read the totals on this page as recorded deaths, not as all the deaths.

### Reading the data

#### What makes a row

The basic unit is the event, one incident of lethal violence at a given place and time. To count, it must be armed force used by an organised actor against another organised actor or against civilians, with at least one direct death (codebook, p. 4).<sup><a href="#s3">3</a></sup> Armed force is read broadly. It covers sticks, stones and fire as well as manufactured weapons. An organised actor is a state's government, a group that has announced a name, or an unnamed group whose violence against a similar group forms a clear, connected pattern.

The word that matters most is "direct". A direct death comes from combat between warring parties or from violence against civilians. Deaths from hunger and disease are outside the definition, so a total here isn't the number of people the war has killed.

There is also a threshold. UCDP's yearly lists include a conflict once it reaches 25 deaths in a calendar year. GED keeps the events of quieter years too, but only for actors, or pairs of actors, that have reached the threshold at some point (codebook, pp. 3 and 5).<sup><a href="#s3">3</a></sup> Before a row exists, someone has to establish who acted, roughly where and when, and that at least one death was reported, even if only in the high estimate. Whatever fails those tests leaves no mark in the file.

#### Where and when, roughly

Every event has coordinates, but a code called `where_prec` says what they stand for. Sometimes the exact spot is known. Sometimes only an administrative area is known, and the point is one picked to stand for it (codebook, p. 10). `date_prec` works the same way for dates and runs from an exact day to a period of up to a year (codebook, pp. 11 to 12).<sup><a href="#s3">3</a></sup>

Of the 1,801 events since April 2023, 122 (6.8%) are placed only to a state, a line or loose area, or the country. For 66 (3.7%), the date is known only to within a week or more. Most rows are better located and dated than that.

<figure class="plate" id="figure-6">
<p class="plate-label"><span>Sudan events since 15 April 2023, by precision</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/conflict-dataset-essay/plate-1-narrow.svg" width="320" height="242" /><img src="/work/conflict-dataset-essay/plate-1.svg" alt="Two unit charts, one square per 100 events. For place, a small outlined part marks the 122 events of 1,801 that are coarsely located. For date, a smaller outlined part marks the 66 that are coarsely dated." width="520" height="190" /></picture></div>
<figcaption>Each square is 100 events. Filled squares are the more precise records and outlined parts are the coarse ones.</figcaption>
<p class="source">Source: UCDP GED 26.1. Licence: CC BY 4.0. Code: analysis/conflict-dataset-essay/.</p>
</figure>

These shares count rows, not deaths. A coarse record can be a very large one. The El Fasher record with 32,505 in the best estimate spans more than a month, so plotting it as one dot on one date would claim more than the source knows.

#### What is outside the frame

Deaths that aren't direct are left out. So is the movement of people. An event needs a death, and the codebook never mentions displacement (codebook, p. 4). The section on [displacement](#displacement-from-sudan) uses a different source and counts people in a situation at the end of a year. I read the two side by side and don't add them.

Other things are left out because nobody reported them. GED is built from global newswire reporting, the BBC's monitoring of local news, and secondary sources such as local media, organisation reports, books and social media (codebook, p. 13). The codebook says the quality and quantity of reporting differ greatly between periods and areas, and that this can affect how many of the real events get coded (codebook, pp. 14 to 15).<sup><a href="#s3">3</a></sup> The file can't say how big the gap is. An empty place on the map may be quiet, or it may be a place nobody reported from.

#### Three rules

I follow three rules when I read it. **Give the range.** Quote the best estimate with its low and high, and say it covers direct deaths in recorded events. **Check the precision codes.** Look at `where_prec` and `date_prec` before drawing a map or a timeline. **Keep preliminary data apart.** UCDP's monthly candidate events come ahead of the annual release, relax some criteria and don't all survive into the final data (candidate codebook, pp. 2 and 10 to 11).<sup><a href="#s4">4</a></sup> They belong in their own column.

<!-- /part:violence -->

<!-- part:revisions -->

## Preliminary and final death counts

This part covers the whole world for 2025, with Sudan as one case in it.

The Uppsala Conflict Data Program publishes a preliminary file of violent events each month, called candidate data. The checked, final dataset comes the following year. Journalists and analysts often quote the first one because it is there. I wanted to know how far it was from the second.

### By country

<figure class="plate" id="figure-7">
<p class="plate-label"><span>Deaths recorded in 2025, first count and final count</span></p>
<div class="plate-area"><img src="/work/conflict-revisions/pairs.svg" alt="Paired bars of first and final death counts for twelve countries. Ukraine is largest and changed little. Sudan's final count is far above its first count. Nigeria and Syria are lower in the final count." width="320" height="412" /></div>
<figcaption>Grey is the preliminary count, gold the final one. The twelve countries with the most deaths.</figcaption>
<p class="source">Source: UCDP Candidate Events and GED 26.1.<sup><a href="#s1">1</a></sup> Licence: CC BY 4.0. Code: analysis/conflict-revisions/.</p>
</figure>

For the whole world, the first count was 176,464 deaths and the final one 245,464. That is 39.1% more, even though the number of events fell, from 28,140 to 25,770.

Ukraine had the most deaths in both counts: 83,663 first and 90,345 final, which is 8.0% more.

The change is not one direction. Of the 20 countries with at least 1,000 deaths, 6 moved up by more than 25%: Sudan, Haiti, Tanzania, Mexico, Ethiopia and Russia. Sudan went from 13,657 to 75,174, Haiti from 606 to 2,448 and Tanzania from 204 to 1,009. Mexico went from 4,551 to 7,904. 2 moved down by more than 25%. Nigeria fell from 7,696 to 4,158 and Syria from 6,240 to 3,449.

### Where the difference comes from

<figure class="plate" id="figure-8">
<p class="plate-label"><span>Where the change in deaths comes from</span></p>
<div class="plate-area"><img src="/work/conflict-revisions/split.svg" alt="For the world and the five countries that changed most, three bars each: deaths from events added, deaths from events dropped and the change within events kept. Events added are by far the largest for Sudan." width="320" height="508" /></div>
<figcaption>Events added, events dropped and new figures for the same events. All bars share one scale, and the world row gives numbers only.</figcaption>
<p class="source">Source: as above. Code: analysis/conflict-revisions/.</p>
</figure>

UCDP keeps an event's number from the preliminary file to the final one, so I could follow each event. Across the world, events added later account for 90,123 deaths. Events dropped account for 19,485. New figures for the same events took away a net 1,638.

So the difference is mostly about which events are in the data at all. For Sudan, 122 added events hold 62,544 deaths. Two large summary records for El Fasher, with best estimates of 32,505 and 24,173, are in the final data. The [section above](#the-war-since-april-2023) describes them.

<!-- /part:revisions -->

<!-- part:displacement -->

## Displacement from Sudan

UNHCR counts 12,900,343 people from Sudan as displaced at the end of 2025.<sup><a href="#s8">8</a></sup> Of those, 9,139,309 were still inside the country, 2,820,737 were refugees abroad and 940,297 were asylum-seekers abroad. Ten years earlier, at the end of 2015, the total was 3,888,223.

### Stocks, not flows

Each figure is a stock: how many people were in that situation on the last day of a year. It isn't how many fled that year, and it moves when people return, change status or when a source revises its data.

I keep three groups apart: **internally displaced people (IDPs)**, who are displaced inside their own country, **refugees**, and **asylum-seekers**, who have applied for [international protection](https://api.unhcr.org/docs/refugee-statistics.html), with the last two counted by the country hosting them.

### At each year end

<figure class="plate" id="figure-9">
<p class="plate-label"><span>People from Sudan displaced, end of each year</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/displacement/plate-1-narrow.svg" width="320" height="400" /><img src="/work/displacement/plate-1.svg" alt="Stacked bars for the end of each year from 2015 to 2025, showing internally displaced people, refugees and asylum-seekers. The total rises steeply in 2023 and 2024 and is lower at the end of 2025." width="520" height="380" /></picture></div>
<figcaption>Stacked year-end stocks. The legend carries the values for the last bar. Internally displaced people are the largest group in every year.</figcaption>
<p class="source">Source: <a href="https://www.unhcr.org/refugee-statistics/">UNHCR Refugee Population Statistics Database</a> (<a href="https://data.humdata.org/dataset/unhcr-population-data-for-sdn">UNHCR's Sudan dataset on HDX</a>). Licence: <a href="https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets">CC BY 4.0</a>. Totals and charts are derived from the data. No endorsement by UNHCR is implied. Code: analysis/displacement/.</p>
</figure>

At the end of 2022 the total was 4,476,743. A year later it was 10,803,647, and at the end of 2024 it was 14,336,878. By the end of 2025 it was 1,436,535 lower. The lower total doesn't mean things simply got better. Internally displaced people fell by 2,420,661, while refugees rose by 726,364 and asylum-seekers by 257,762. The same data also record 2,913,113 returns of internally displaced people and 651,456 returns of refugees in 2025.

### Where refugees and asylum-seekers lived

<figure class="plate" id="figure-10">
<p class="plate-label"><span>Where refugees and asylum-seekers from Sudan lived, end-2025</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/displacement/plate-2-narrow.svg" width="320" height="508" /><img src="/work/displacement/plate-2.svg" alt="Figures of people, one per 50,000, for each host country. Chad has the most, followed by Egypt, Libya and South Sudan." width="520" height="491" /></picture></div>
<figcaption>Each figure is 50,000 people. A cut figure is a remainder. The eight largest host countries, then all others together.</figcaption>
<p class="source">Source: <a href="https://www.unhcr.org/refugee-statistics/">UNHCR Refugee Population Statistics Database</a> (<a href="https://data.humdata.org/dataset/unhcr-population-data-for-sdn">UNHCR's Sudan dataset on HDX</a>). Licence: <a href="https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets">CC BY 4.0</a>. Totals and charts are derived from the data. No endorsement by UNHCR is implied. Code: analysis/displacement/.</p>
</figure>

There were 3,761,034 refugees and asylum-seekers from Sudan. Chad hosted 1,334,595 of them, or 35.5%. Chad, Egypt and Libya together hosted 2,807,962, or 74.7%. The mix differs by country. In Chad nearly all are recorded as refugees. In Egypt 796,517 are recorded as asylum-seekers and 37,684 as refugees. That depends on how each country registers and decides claims, so it doesn't tell you who needs more help.

### Change from one year end to the next

<figure class="plate" id="figure-11">
<p class="plate-label"><span>Change from the previous year end</span></p>
<div class="plate-area" style="overflow-x:auto">
<table>
<thead><tr><th scope="col">End of</th><th scope="col">IDPs</th><th scope="col">Refugees</th><th scope="col">Asylum-seekers</th><th scope="col">Total</th></tr></thead>
<tbody>
<tr><th scope="row">2023</th><td>+5,500,105</td><td>+659,735</td><td>+167,064</td><td>+6,326,904</td></tr>
<tr><th scope="row">2024</th><td>+2,507,148</td><td>+597,450</td><td>+428,633</td><td>+3,533,231</td></tr>
<tr><th scope="row">2025</th><td>-2,420,661</td><td>+726,364</td><td>+257,762</td><td>-1,436,535</td></tr>
</tbody>
</table>
</div>
<figcaption>The war years. Earlier years are in the chart above. A change in a stock is not the number of people who fled, because returns, births, deaths, recognition of claims and data revisions move it too.</figcaption>
<p class="source">Source: <a href="https://www.unhcr.org/refugee-statistics/">UNHCR Refugee Population Statistics Database</a> (<a href="https://data.humdata.org/dataset/unhcr-population-data-for-sdn">UNHCR's Sudan dataset on HDX</a>). Licence: <a href="https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets">CC BY 4.0</a>. Totals and charts are derived from the data. No endorsement by UNHCR is implied. Code: analysis/displacement/.</p>
</figure>

<!-- /part:displacement -->

<!-- part:funding -->

## Sudan appeal funding

Counting money passed on as well as money given directly, national and local NGOs appear for US$22.9 million of the funding reported to Sudan's 2025 plan. That is 1.4%. The plan asked for $4.16 billion and $1.66 billion was reported, 40% of it.<sup><a href="#s11">11</a></sup>

Each year the UN and its partners publish a plan for Sudan with a price on it. Donors and agencies then report their money to OCHA's Financial Tracking Service. For 2025 the gap between the ask and the reports was $2.5 billion.

### Year by year

<figure class="plate" id="figure-12">
<p class="plate-label"><span>Asked for and reported, 2018 to 2026</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-funding/plate-1-narrow.svg" width="320" height="406" /><img src="/work/sudan-funding/plate-1.svg" alt="Bars for each plan year from 2018 to 2026 showing the amount asked for and the funding reported. The 2025 plan asked for the most and 40 percent of it was reported." width="520" height="406" /></picture></div>
<figcaption>The outline is what the plan asked for. The filled bar is what was reported against it.</figcaption>
<p class="source">Source: <a href="https://fts.unocha.org/plans/1220/summary">OCHA Financial Tracking Service</a>. Licence: <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Code: analysis/sudan-funding/.</p>
</figure>

The best covered year was 2024, at 70.1%. The worst of the finished years was 2021, at 37.9%. The 2026 plan is still open, and reports often arrive late, so its bar will move.

### Which sectors

<figure class="plate" id="figure-13">
<p class="plate-label"><span>The 2025 plan by sector</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-funding/plate-2-narrow.svg" width="320" height="566" /><img src="/work/sudan-funding/plate-2.svg" alt="Bars for each sector of the 2025 plan. Food security asked for the most. Refugee response, logistics and site management had small shares reported." width="520" height="566" /></picture></div>
<figcaption>Sectors are sorted by what they asked for. Money reported for several sectors at once is not in any bar.</figcaption>
<p class="source">Source: <a href="https://fts.unocha.org/plans/1220/summary">OCHA Financial Tracking Service</a>. Licence: <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Code: analysis/sudan-funding/.</p>
</figure>

Food security is the largest sector and had 49.7% reported. Refugee response had 8.9% and nutrition 18.5%. Not all of the money can be placed. $90.1 million was reported for more than one sector together, and $52.8 million had no sector given. So a low bar can partly mean money that was not labelled.

### Who paid

<figure class="plate" id="figure-14">
<p class="plate-label"><span>The 8 largest sources for the 2025 plan</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-funding/plate-3-narrow.svg" width="320" height="348" /><img src="/work/sudan-funding/plate-3.svg" alt="Bars for the eight largest sources of funding to the 2025 plan. The United States is largest, followed by the European Commission and the United Kingdom." width="520" height="348" /></picture></div>
<figcaption>Sources as the tracker names them. Some are pooled funds or banks and not single governments.</figcaption>
<p class="source">Source: <a href="https://fts.unocha.org/plans/1220/donors">OCHA Financial Tracking Service</a>. Licence: <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Code: analysis/sudan-funding/.</p>
</figure>

The tracker lists 109 sources for the plan. The 8 largest gave 64.8% of the total, and the first three gave 43.9%.

### Who received it first

<figure class="plate" id="figure-15">
<p class="plate-label"><span>First recipients of money reported to the 2025 plan</span></p>
<div class="plate-area"><img src="/work/sudan-funding/recipients.svg" alt="Bars of first recipients. UN agencies received about two thirds. National and local NGOs received under one percent directly." width="320" height="172" /></div>
<figcaption>Who the money went to first. Pledges are left out, as they are in the totals.</figcaption>
<p class="source">Source: FTS individual flows for plan 1220. Code: analysis/sudan-funding-flows/.</p>
</figure>

I read the 868 flows behind the 2025 total one by one. UN agencies were the first recipient of 65.3%, international NGOs of 19.4% and the UN's pooled fund for Sudan of 10.2%. National NGOs got 0.5% directly and local NGOs 0.3%.

The system also records money passed on. Of US$178.4 million in those onward flows, 90.1% went to international NGOs. Counting both steps, national and local NGOs appear for US$22.9 million, or 1.4% of the total. The real share is likely higher, because many sub-grants to local partners are never reported.

### Sudan beside other appeals

Plans are often compared by the share of money they received. That hides scale, because a plan can be 40% funded and still have little for each person. So I divided the reported money by the people in need.<sup><a href="#s12">12</a></sup> The middle of 36 appeals for 2025 had US$28.4 reported for each person in need, and 11 had less than US$10. Zimbabwe had US$2.8 and Zambia US$3.5. Afghanistan had US$43.9 and Sudan US$54.7. Ukraine had US$130.6, and the Palestinian territory US$821.

<figure class="plate" id="figure-16">
<p class="plate-label"><span>US$ reported per person in need, 2025</span></p>
<div class="plate-area"><img src="/work/appeals-per-person/ranked.svg" alt="Ranked bars of dollars reported per person in need for 36 appeals. Zimbabwe, Zambia, Mozambique's drought appeal and Malawi are at the bottom with under four dollars. The Palestinian territory is far above all others." width="320" height="714" /></div>
<figcaption>Sudan in rose, Afghanistan in green. One bar is cut off at 200 dollars.</figcaption>
<p class="source">Source: OCHA plan caseloads and FTS funding. Code: analysis/appeals-per-person/.</p>
</figure>

Sudan's plan asked for US$198.8 for each person it aimed to reach, and US$79.5 was reported. The middle appeal received 29% of what it asked for. Together the 36 appeals asked for US$34.6 billion and US$13.9 billion was reported.

<!-- /part:funding -->

## What this adds up to

UCDP records a best estimate of 96,993 direct deaths in Sudan from 15 April 2023 to the end of 2025, within a range of 41,574 to 119,978. UNHCR counts 12,900,343 people from Sudan as displaced at the end of 2025. The 2025 response plan asked for $4.16 billion and $1.66 billion was reported, 40% of it. Each figure is a floor or a partial record in its own way, and none of them measures the whole cost of the war.

**The evidence supports**

- 2025 is the deadliest year recorded since 1989, at 75,174 (20,890 to 90,837).
- 58.4% of the best estimate since April 2023 is in two El Fasher summary records.
- First counts can be far from final ones. Sudan's 2025 count moved from 13,657 to 75,174, mostly through events added later.
- The war years drove the rise in displacement, with +6,326,904 in 2023 and +3,533,231 in 2024.
- Chad, Egypt and Libya together host 74.7% of refugees and asylum-seekers from Sudan.
- UN agencies were the first recipient of 65.3% of the money reported to the 2025 plan. National and local NGOs appear for 1.4%.

**It does not support**

- A death toll of the war, since hunger and disease are outside the definition.
- A general bias in preliminary counts. Across the world some countries rose, some fell and the largest hardly moved.
- Reading the 2025 fall in displacement as recovery.
- Judging what reached people from reported funding.

**What I would do with it**

- Quote every death figure as a range and call it recorded direct deaths.
- Label preliminary counts as preliminary, and treat an early count as a floor where access is cut off.
- Quote internal and cross-border displacement separately, as year-end stocks.
- Quote the 40% together with the money per person in need.

## Method notes

### Violence recorded in Sudan

- Sudan is selected by `country_id` 625, the Gleditsch and Ward number. South Sudan is 626 and is excluded: the file holds 5,283 rows for Sudan and 1,054 for South Sudan.
- "Since April 2023" means events starting on or after 15 April 2023.
- Ranges are the sum of the low estimates and the sum of the high estimates across records. They are not statistical confidence intervals.
- In 12 of the Sudan rows the best estimate lies outside that row's own low to high. Most of them are summary records, which the codebook says can do this (codebook, p. 25). The rows are kept as published, and every yearly total still falls inside its range.
- The 2026 series joins the January to September and October candidate files, matched on event id, with the later file taking precedence.
- The state chart uses UCDP's first-level area for each event. Events with no area recorded are shown as their own row.
- No text from source articles is published here.

### Preliminary and final death counts

- Preliminary means the compiled January to September 2025 file, then the October, November and December files. A later file replaces an event it repeats.
- Final means the 2025 events in GED 26.1.
- Events are matched on the UCDP event id. An event that moved to another country counts as dropped from one and added to the other.

### Displacement from Sudan

- Data come from the UNHCR population API with `coo=SDN` and `cf_type=ISO`. Responses are saved as received.
- The latest end year is 2025. The API also returns mid-year figures for 2026. They are not mixed into this series.
- The total is the sum of internally displaced people, refugees and asylum-seekers. "Other people in need of international protection" is not reported for Sudan in any of these years, so it is left empty rather than counted as zero.
- Return figures are shown for context and are not subtracted from any stock.
- The host-country rows add up to the same 3,761,034 as the country-of-origin total.
- UNHCR's [description of its Sudan dataset](https://data.humdata.org/dataset/unhcr-population-data-for-sdn) says the statistics are collated primarily from governments hosting these populations, UNHCR's own registration data and, more rarely, data published by non-governmental organisations. UNHCR says its internal displacement figures are not a complete picture, and points to the [Internal Displacement Monitoring Centre](https://www.internal-displacement.org/) for a fuller one.<sup><a href="#s3">3</a></sup> I don't use that centre's estimates here.
- UNHCR's [terms of use for datasets](https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets) give CC BY 4.0 for this database. The HDX page carries an older CC BY 3.0 IGO label. I follow the publisher's terms.

### Sudan appeal funding

- One response plan per year. The separate pandemic envelopes of 2020 are left out.
- Plan totals use the tracker's revised requirement.
- Sector figures are the money reported for that one sector. Single, shared and unlabelled amounts add up to the plan total.
- Reported funding includes money committed and not only money paid out. Figures are what the tracker held on 2026-12-14.
- Sudan also received $117.8 million in 2025 outside the plan. The country total was $1.78 billion.
- For the comparison, 46 plans are listed for 2025. I kept the 36 country and flash appeals that have a caseload and a requirement. Regional refugee plans overlap country plans, so they are out.
- Myanmar and Mozambique each have more than one appeal. I keep them apart.
- Cuba and the Philippines show more reported than asked.

## Sources

1. <span id="s1"></span>Uppsala Conflict Data Program, [UCDP Georeferenced Event Dataset (GED) Global version 26.1](https://ucdp.uu.se/downloads/), accessed 2026-12-14. Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite:
   - Shawn Davies, Therése Pettersson, Magnus Öberg, Organized violence 1989–2025, and violent political protests, Journal of Peace Research, 2026. https://doi.org/10.1093/jopres/xjag046
   - Sundberg, Ralph and Erik Melander (2013) Introducing the UCDP Georeferenced Event Dataset. Journal of Peace Research 50(4).
2. <span id="s2"></span>Uppsala Conflict Data Program, [UCDP Candidate Events Dataset version 26.0.X](https://ucdp.uu.se/downloads/) (January to September 2026 and October 2026), accessed 2026-12-14. Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite:
   - Hegre, Håvard, Mihai Croicu, Kristine Eck, and Stina Högbladh (July 2020) Introducing the UCDP Candidate Events Dataset. Research & Politics
3. <span id="s3"></span>Uppsala Conflict Data Program, [UCDP GED codebook, version 26.1](https://ucdp.uu.se/downloads/ged/ged261.pdf), accessed 2026-12-14. Page numbers in the text refer to it.
4. <span id="s4"></span>Uppsala Conflict Data Program, [UCDP Candidate Events Dataset codebook, version 1.5](https://ucdp.uu.se/downloads/candidateged/ucdp-candidate-codebook1.5.pdf), accessed 2026-12-14. Page numbers in the text refer to it where the text says candidate codebook.
5. <span id="src-sfa"></span><span id="s5"></span>Ministry of Foreign Affairs of the Netherlands, [General country of origin information report on Sudan](https://www.government.nl/site/binaries/site-content/collections/documents/2025/12/01/general-country-of-origin-information-report-on-sudan-december-2025/General+Country+of+Origin+Information+Report+on+Sudan+December+2025.pdf), December 2025, accessed 2026-12-14. Used only for what the SFA is.
6. <span id="src-lshtm"></span><span id="s6"></span>Dahab, M. and others, [War-time mortality in Sudan: a multiple systems estimation analysis](https://www.thelancet.com/journals/langlo/article/PIIS2214-109X(25)00228-1/fulltext), The Lancet Global Health, September 2025, accessed 2026-12-14. See also the [school's summary of the first version](https://www.lshtm.ac.uk/newsevents/news/2024/invisible-and-severe-death-toll-sudan-conflict-revealed), 13 November 2024.
7. <span id="s7"></span>Natural Earth, [Admin 0 countries, 1:50m](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/), public domain under its [terms of use](https://www.naturalearthdata.com/about/terms-of-use/), accessed 2026-12-15.
8. <span id="s8"></span>UNHCR, [UNHCR Refugee Population Statistics Database](https://www.unhcr.org/refugee-statistics/), accessed 2026-12-14 through the [population API](https://api.unhcr.org/docs/refugee-statistics.html). No endorsement by UNHCR is implied.
9. <span id="s9"></span>UNHCR, [Sudan: data on forcibly displaced populations and stateless persons](https://data.humdata.org/dataset/unhcr-population-data-for-sdn) (Humanitarian Data Exchange), accessed 2026-12-14. Labelled CC BY 3.0 IGO there.
10. <span id="s10"></span>UNHCR, [Refugee Data Finder methodology](https://www.unhcr.org/refugee-statistics/methodology/), release of 11 June 2026, accessed 2026-12-14.
11. <span id="s11"></span>United Nations Office for the Coordination of Humanitarian Affairs, [Financial Tracking Service](https://fts.unocha.org/plans/1220/summary), accessed 2026-12-14 through its [public API](https://api.hpc.tools/docs/v2/). [Terms of use](https://fts.unocha.org/content/terms-use). Licence: CC BY 4.0. This page is my own comparison based on Financial Tracking Service data.
12. <span id="s12"></span>OCHA, [Humanitarian Programme Cycle API](https://api.hpc.tools/v1/public/plan/year/2025), 2025 plans and caseloads, accessed 2026-12-14. Funding by plan is from the Financial Tracking Service, source 1.
