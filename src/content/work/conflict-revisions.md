---
title: "Preliminary and final death counts"
summary: "How much the preliminary counts of deaths in armed violence for 2025 differed from the final ones, by country and event by event."
group: "Conflict, displacement and aid"
kind: "Data analysis"
status: "done"
date: "2026-12-14"
period: {"label": "Covers", "value": "calendar year 2025", "short": "2025"}
updated: "December 2026"
downloaded: "2026-12-14"
code: ["conflict-revisions"]
order: 4
plates: 2
sources: ["UCDP Candidate Events, 2025", "UCDP GED 26.1"]
licence: "Data: CC BY 4.0, Uppsala Conflict Data Program."
stats: [{"k": "deaths in 2025 worldwide, first count", "v": "176,464"}, {"k": "deaths in 2025 worldwide, final count", "v": "245,464"}, {"k": "Sudan, final count against first", "v": "75,174 v 13,657"}]
facts: [{"k":"Unit","v":"Deaths, UCDP best estimate"}]
---

The Uppsala Conflict Data Program publishes a preliminary file of violent events each month, called candidate data. The checked, final dataset comes the following year. Journalists and analysts often quote the first one because it is there. I wanted to know how far it was from the second.

## By country

<figure class="plate" id="plate-1">
<p class="plate-label"><span>Deaths recorded in 2025, first count and final count</span></p>
<div class="plate-area"><img src="/work/conflict-revisions/pairs.svg" alt="Paired bars of first and final death counts for twelve countries. Ukraine is largest and changed little. Sudan's final count is far above its first count. Nigeria and Syria are lower in the final count." width="320" height="412" /></div>
<figcaption>Grey is the preliminary count, gold the final one. The twelve countries with the most deaths.</figcaption>
<p class="source">Source: UCDP Candidate Events and GED 26.1.<sup><a href="#s1">1</a></sup> Licence: CC BY 4.0. Code: analysis/conflict-revisions/.</p>
</figure>

For the whole world, the first count was 176,464 deaths and the final one 245,464. That is 39.1% more, even though the number of events fell, from 28,140 to 25,770.

Ukraine had the most deaths in both counts: 83,663 first and 90,345 final, which is 8.0% more.

The change is not one direction. Of the 20 countries with at least 1,000 deaths, 6 moved up by more than 25%: Sudan, Haiti, Tanzania, Mexico, Ethiopia and Russia. Sudan went from 13,657 to 75,174, Haiti from 606 to 2,448 and Tanzania from 204 to 1,009. Mexico went from 4,551 to 7,904. 2 moved down by more than 25%. Nigeria fell from 7,696 to 4,158 and Syria from 6,240 to 3,449.

## Where the difference comes from

<figure class="plate" id="plate-2">
<p class="plate-label"><span>Where the change in deaths comes from</span></p>
<div class="plate-area"><img src="/work/conflict-revisions/split.svg" alt="For the world and the five countries that changed most, three bars each: deaths from events added, deaths from events dropped and the change within events kept. Events added are by far the largest for Sudan." width="320" height="508" /></div>
<figcaption>Events added, events dropped and new figures for the same events. All bars share one scale, and the world row gives numbers only.</figcaption>
<p class="source">Source: as above. Code: analysis/conflict-revisions/.</p>
</figure>

UCDP keeps an event's number from the preliminary file to the final one, so I could follow each event. Across the world, events added later account for 90,123 deaths. Events dropped account for 19,485. New figures for the same events took away a net 1,638.

So the difference is mostly about which events are in the data at all. For Sudan, 122 added events hold 62,544 deaths. Two large summary records for El Fasher, with best estimates of 32,505 and 24,173, are in the final data. [The Sudan page](/work/sudan-conflict/) describes them.

## What this adds up to

The final 2025 count for the world was 245,464 deaths, which is 39.1% above the preliminary 176,464. The number of events fell over the same period, from 28,140 to 25,770. So the change comes from which events are in the data and not from a general rise in how many people each event killed.

**The evidence supports**

- The change is mostly which events are in the data. Added events hold 90,123 deaths and dropped events hold 19,485. New figures for the events that stayed took away a net 1,638.
- The direction varies by country. Of 20 countries with at least 1,000 deaths, 6 rose more than 25% and 2 fell more than 25%.
- Ukraine, the largest, moved 8.0%.
- Sudan moved from 13,657 to 75,174, and 122 added events hold 62,544 of that.

**It does not support**

- A general bias in preliminary data. Some countries rose, some fell and the largest hardly moved.
- A rule for other years, since this is one year.
- Treating GED 26.1 as final for good, because the final data can change again in later versions.
- Calling a change an error. UCDP says the candidate data are preliminary and checks them later.

**What I would do with it**

- Label preliminary counts as preliminary.
- Where access is cut off, treat an early count as a floor.
- Not compare one country's preliminary count with another's final count.

## Method notes

- Preliminary means the compiled January to September 2025 file, then the October, November and December files. A later file replaces an event it repeats.
- Final means the 2025 events in GED 26.1.
- Events are matched on the UCDP event id. An event that moved to another country counts as dropped from one and added to the other.

## Sources

1. <span id="s1"></span>Uppsala Conflict Data Program, [downloads: candidate events and GED 26.1](https://ucdp.uu.se/downloads/), accessed 2026-12-14. CC BY 4.0.
