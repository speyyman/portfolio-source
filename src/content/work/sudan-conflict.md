---
title: "Sudan conflict data"
summary: "What has been recorded about violence in Sudan since 1989, and about the war that began in April 2023. I give every death figure as a range."
group: "Conflict, displacement and aid"
kind: "Data analysis"
status: "done"
date: "2026-12-14"
period: {"label": "Covers", "value": "1989 to 2025, with 2026 preliminary", "short": "1989–2025"}
updated: "December 2026"
downloaded: "2026-12-14"
code: ["sudan-conflict", "sudan-conflict-months", "conflict-dataset-essay"]
order: 1
see: ["displacement", "sudan-funding", "conflict-revisions"]
plates: 6
sources: ["UCDP GED 26.1", "UCDP Candidate Events 26.0.X"]
stats: [{"k": "events recorded since 15 April 2023", "v": "1,801"}, {"k": "deaths, best estimate", "v": "96,993"}, {"k": "low to high", "v": "41,574–119,978"}, {"k": "of the best estimate is in two El Fasher records", "v": "58.4%"}]
facts: [{"k":"Unit","v":"Recorded events of organised violence"}]
---

I put this together to understand what has been recorded about the war in Sudan. I used the Uppsala Conflict Data Program (UCDP), which logs violent events one at a time.<sup><a href="#s1">1</a></sup> From 15 April 2023 to the end of 2025, it records 1,801 events of organised violence in Sudan.

Its best estimate is 96,993 deaths, but I'd be careful with that number. Adding up the low estimates gives 41,574, and the high ones give 119,978. More than half of the best estimate comes from just two records.

## What the data counts

UCDP counts three types of organised violence. In **state-based** conflict at least one side is a government. **Non-state** conflict is between organised groups, and neither one is a government. **One-sided** violence is force used by a government or an organised group against civilians.

Each event carries three estimates of the dead. The best is the most reliable figure in the sources, the low is the most conservative, and the high is the highest reliable one (codebook, pp. 4 to 5).<sup><a href="#s3">3</a></sup> What counts as an event, and what the file leaves out, is covered in [Reading the data](#reading-the-data).

## Who is fighting

In these records, the war is mainly between the Government of Sudan and the Rapid Support Forces (RSF). UCDP also lists the Sudan Founding Alliance (SFA), a coalition led by the RSF.<sup><a href="#s5">5</a></sup> Most of the state-based fighting since April 2023 pits the government against one of these two. Most of the deaths recorded as violence against civilians are listed under the SFA, including the two large El Fasher records.

## Since 1989

<figure class="plate" id="plate-1">
<p class="plate-label"><span>Deaths in organised violence in Sudan, 1989-2025</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-conflict/plate-1-narrow.svg" width="320" height="490" /><img src="/work/sudan-conflict/plate-1.svg" alt="Bar chart of recorded deaths per year in Sudan from 1989 to 2025 with low to high lines, and an outlined preliminary bar for 2026. The largest bar is 2025. A small panel redraws 1989 to 2022 at a larger scale." width="520" height="330" /></picture></div>
<figcaption>One bar per year shows the best estimate, and the thin line runs from low to high. The outlined bar is preliminary data for January to October 2026. 2025 is far larger than any earlier year, so the inset redraws 1989 to 2022 at its own scale.</figcaption>
<p class="source">Source: UCDP GED 26.1 and Candidate Events. Licence: CC BY 4.0. Code: analysis/sudan-conflict/.</p>
</figure>

Across all the years, the records add up to 195,546 deaths, with a low of 138,482 and a high of 310,056. Before 2023 the highest year is 2004, with a best estimate of 9,712 (9,547 to 36,073). The years since are 14,770 (14,648 to 21,730) in 2023, 7,103 (6,090 to 7,465) in 2024 and 75,174 (20,890 to 90,837) in 2025.

The 2025 figures moved a great deal between the preliminary and the final data. [Preliminary and final death counts](/work/conflict-revisions/) shows by how much.

UCDP has also published early candidate data for 2026.<sup><a href="#s2">2</a></sup> This preliminary series holds 520 events, with a best estimate of 4,959, a low of 4,796 and a high of 5,785. They will be revised, so I haven't added them to any total above.

## The war since April 2023

<figure class="plate" id="plate-2">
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

<figure class="plate" id="plate-3">
<p class="plate-label"><span>Where, since April 2023</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-conflict/plate-3-narrow.svg" width="320" height="346" /><img src="/work/sudan-conflict/plate-3.svg" alt="Horizontal bars of recorded deaths by state since April 2023, with low to high whiskers. North Darfur is far the largest at 70,106, then West Darfur at 10,782 and Khartoum at 3,273." width="520" height="346" /></picture></div>
<figcaption>The ten states with the highest best estimate, then records with no state, then all other states together. The line on each bar runs from low to high.</figcaption>
<p class="source">Source: UCDP GED 26.1. Licence: CC BY 4.0. Code: analysis/sudan-conflict/.</p>
</figure>

North Darfur holds 70,106 of the best estimate, which includes both El Fasher records. West Darfur has 10,782 and Khartoum 3,273. For 15 events no state is recorded.

## Where

<figure class="plate" id="plate-4">
<p class="plate-label"><span>Recorded event locations since April 2023</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/sudan-conflict/plate-4-narrow.svg" width="320" height="351" /><img src="/work/sudan-conflict/plate-4.svg" alt="Dots at the recorded locations of events in Sudan since April 2023, on an outline of Sudan with El Fasher, Khartoum and El Geneina labelled." width="520" height="577" /></picture></div>
<figcaption>One dot per recorded event, all the same size. This is not a map of deaths. Where only an area is known, the dot sits on a point that stands for the area. Boundaries are from Natural Earth (public domain) and are shown for orientation only. Each town is placed where UCDP puts its exact-precision events for that town. Three of the 1,801 dots fall just outside the outline, because recorded coordinates can sit on a border.</figcaption>
<p class="source">Source: UCDP GED 26.1. Licence: CC BY 4.0. Boundaries: Natural Earth.<sup><a href="#s7">7</a></sup> Code: analysis/sudan-conflict/.</p>
</figure>

## Month by month

<figure class="plate" id="plate-5">
<p class="plate-label"><span>Deaths by month since April 2023</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px)" srcset="/work/sudan-conflict/months-narrow.svg" width="320" height="226" /><img src="/work/sudan-conflict/months.svg" alt="Monthly deaths since April 2023. Most months are low compared with October 2025, which is far higher than any other." width="600" height="226" /></picture></div>
<figcaption>Best estimates by the month each record starts. Grey months are preliminary.</figcaption>
<p class="source">Source: UCDP GED 26.1 and Candidate Events, as above. Code: analysis/sudan-conflict-months/.</p>
</figure>

October 2025 holds 61,369 of the 96,993 deaths in the final data, or 63%. That is mostly the two El Fasher records, which are dated from that month. The next highest month is April 2023 with 7,545. The middle month has 757. An average over these months would describe none of them.

## How this compares with other counts

A team at the London School of Hygiene & Tropical Medicine estimated deaths in Khartoum State from 15 April 2023 to 4 June 2024.<sup><a href="#s6">6</a></sup> They compared separate lists of the dead and estimated how many appear on none of them. Over the same dates, here is what each source says.

| Count | Area | Deaths |
|---|---|---:|
| UCDP, events in this data | Khartoum State | 1,701 |
| Study estimate, deaths from injuries inflicted on purpose | Khartoum State | 26,024 (95% interval 12,570 to 58,704) |
| Study estimate, all causes | Khartoum State | 61,202 (95% interval 22,286 to 209,151) |
| UCDP, events in this data | All of Sudan | 16,626 |
| ACLED, as quoted by the study<sup><a href="#s6">6</a></sup> | All of Sudan | 20,178 |

These don't measure the same thing. UCDP and ACLED add up deaths that someone reported from a particular incident. The study estimates the deaths nobody listed too. The gap in Khartoum is why I read the totals on this page as recorded deaths, not as all the deaths.

## Reading the data

### What makes a row

The basic unit is the event, one incident of lethal violence at a given place and time. To count, it must be armed force used by an organised actor against another organised actor or against civilians, with at least one direct death (codebook, p. 4).<sup><a href="#s3">3</a></sup> Armed force is read broadly. It covers sticks, stones and fire as well as manufactured weapons. An organised actor is a state's government, a group that has announced a name, or an unnamed group whose violence against a similar group forms a clear, connected pattern.

The word that matters most is "direct". A direct death comes from combat between warring parties or from violence against civilians. Deaths from hunger and disease are outside the definition, so a total here isn't the number of people the war has killed.

There is also a threshold. UCDP's yearly lists include a conflict once it reaches 25 deaths in a calendar year. GED keeps the events of quieter years too, but only for actors, or pairs of actors, that have reached the threshold at some point (codebook, pp. 3 and 5).<sup><a href="#s3">3</a></sup> Before a row exists, someone has to establish who acted, roughly where and when, and that at least one death was reported, even if only in the high estimate. Whatever fails those tests leaves no mark in the file.

### Where and when, roughly

Every event has coordinates, but a code called `where_prec` says what they stand for. Sometimes the exact spot is known. Sometimes only an administrative area is known, and the point is one picked to stand for it (codebook, p. 10). `date_prec` works the same way for dates and runs from an exact day to a period of up to a year (codebook, pp. 11 to 12).<sup><a href="#s3">3</a></sup>

Of the 1,801 events since April 2023, 122 (6.8%) are placed only to a state, a line or loose area, or the country. For 66 (3.7%), the date is known only to within a week or more. Most rows are better located and dated than that.

<figure class="plate" id="plate-6">
<p class="plate-label"><span>Sudan events since 15 April 2023, by precision</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/conflict-dataset-essay/plate-1-narrow.svg" width="320" height="242" /><img src="/work/conflict-dataset-essay/plate-1.svg" alt="Two unit charts, one square per 100 events. For place, a small outlined part marks the 122 events of 1,801 that are coarsely located. For date, a smaller outlined part marks the 66 that are coarsely dated." width="520" height="190" /></picture></div>
<figcaption>Each square is 100 events. Filled squares are the more precise records and outlined parts are the coarse ones.</figcaption>
<p class="source">Source: UCDP GED 26.1. Licence: CC BY 4.0. Code: analysis/conflict-dataset-essay/.</p>
</figure>

These shares count rows, not deaths. A coarse record can be a very large one. The El Fasher record with 32,505 in the best estimate spans more than a month, so plotting it as one dot on one date would claim more than the source knows.

### What is outside the frame

Deaths that aren't direct are left out. So is the movement of people. An event needs a death, and the codebook never mentions displacement (codebook, p. 4). My page on [displacement from Sudan](/work/displacement/) uses a different source and counts people in a situation at the end of a year. I read the two side by side and don't add them.

Other things are left out because nobody reported them. GED is built from global newswire reporting, the BBC's monitoring of local news, and secondary sources such as local media, organisation reports, books and social media (codebook, p. 13). The codebook says the quality and quantity of reporting differ greatly between periods and areas, and that this can affect how many of the real events get coded (codebook, pp. 14 to 15).<sup><a href="#s3">3</a></sup> The file can't say how big the gap is. An empty place on the map may be quiet, or it may be a place nobody reported from.

### Three rules

I follow three rules when I read it. **Give the range.** Quote the best estimate with its low and high, and say it covers direct deaths in recorded events. **Check the precision codes.** Look at `where_prec` and `date_prec` before drawing a map or a timeline. **Keep preliminary data apart.** UCDP's monthly candidate events come ahead of the annual release, relax some criteria and don't all survive into the final data (candidate codebook, pp. 2 and 10 to 11).<sup><a href="#s4">4</a></sup> They belong in their own column.

## What this adds up to

UCDP records 1,801 events and a best estimate of 96,993 direct deaths in Sudan from 15 April 2023 to the end of 2025. The low to high range is 41,574 to 119,978. Most of that uncertainty sits in two records. These are recorded deaths, so they are a floor and not a count of everyone the war has killed.

**The evidence supports**

- 2025 is the deadliest year recorded since 1989, at 75,174 (20,890 to 90,837). The highest year before the war is 2004, at 9,712.
- 58.4% of the best estimate since April 2023 is in two El Fasher summary records. The other 1,799 records add up to 40,315 (38,401 to 48,300).
- One-sided violence has the largest best estimate (67,406) and the widest range.
- Recorded deaths are a floor. For Khartoum State over the same dates UCDP has 1,701, while the study estimates 26,024 deaths from intentional injury (12,570 to 58,704).

**It does not support**

- A death toll of the war, since hunger and disease are outside the definition.
- A map of deaths, since each dot is one event and says nothing about how many died.
- A trend from the 2026 preliminary series, which has 520 events.
- Claims that need a precise place or date, since 122 events are coarsely placed and 66 coarsely dated.

**What I would do with it**

- Quote the best estimate with its low and high, and call it recorded direct deaths.
- Name the El Fasher records whenever I quote a total since April 2023.
- Keep the preliminary data in its own column.
- Check the precision codes before I map anything.

## Method notes

- Sudan is selected by `country_id` 625, the Gleditsch and Ward number. South Sudan is 626 and is excluded: the file holds 5,283 rows for Sudan and 1,054 for South Sudan.
- "Since April 2023" means events starting on or after 15 April 2023.
- Ranges are the sum of the low estimates and the sum of the high estimates across records. They are not statistical confidence intervals.
- In 12 of the Sudan rows the best estimate lies outside that row's own low to high. Most of them are summary records, which the codebook says can do this (codebook, p. 25). The rows are kept as published, and every yearly total still falls inside its range.
- The 2026 series joins the January to September and October candidate files, matched on event id, with the later file taking precedence.
- The state chart uses UCDP's first-level area for each event. Events with no area recorded are shown as their own row.
- No text from source articles is published here.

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
