---
title: "Sanctions lists: timing and matching"
summary: "For Russian companies sanctioned by the US, the UK and the EU since February 2022: which list came first, how long the others took, and how well tax numbers and names line up across lists."
group: "Sanctions and due diligence"
kind: "Data analysis"
status: "done"
date: "2026-12-14"
period: {"label": "Covers", "value": "listings from 24 February 2022 to 14 December 2026", "short": "2022–2026"}
updated: "December 2026"
downloaded: "2026-12-14"
code: ["sanctions-lag", "name-matching", "name-matching-threshold", "ownership-control", "sanctions-years", "sanctions-list"]
order: 2
see: ["ericsson-due-diligence"]
plates: 6
sources: ["OFAC Specially Designated Nationals list", "UK Sanctions List", "EU consolidated financial sanctions list", "GLEIF LEI records"]
stats: [{"k": "Russian organisations with a tax number, on all three lists", "v": "29"}, {"k": "median days an EU listing came after the US one, for companies the EU did list", "v": "525"}, {"k": "Cyrillic names that found nothing", "v": "287 of 668"}, {"k": "listed companies found when every register name is used", "v": "161 of 177"}]
facts: [{"k":"Coverage","v":"Listings from 24 February 2022"},{"k":"Matching","v":"By Russian tax number, then by name"},{"k":"Screened","v":"Organisations only, no people"},{"k":"Built with","v":"Python standard library; SVG written by the script"}]
---

A company that screens its partners often checks more than one sanctions list, and the lists don't move together. To compare them I first need to know which entry on one list is the same organisation as an entry on another. I match on the Russian tax number first, and the second half of this page tests how far names can do the same job.

## How much the lists overlap

<figure class="plate" id="plate-1">
<p class="plate-label"><span>Russian organisations by list</span></p>
<div class="plate-area"><img src="/work/sanctions-lag/overlap.svg" alt="Bars for each combination of lists. Most matched organisations are on the US list only. Far fewer are on two lists, and 29 are on all three." width="320" height="194" /></div>
<figcaption>Organisations with a tax number, listed since 24 February 2022.</figcaption>
<p class="source">Source: the three lists.<sup><a href="#s1">1</a></sup><sup><a href="#s3">3</a></sup><sup><a href="#s4">4</a></sup> Code: analysis/sanctions-lag/.</p>
</figure>

Since 24 February 2022 the three lists name 3,409 Russian organisations with a tax number between them. Only 29 are on all three. 2,801 are on the US list alone.

Part of that is the data. The US list gives a tax number for 3,085 of the organisations it added in this period. The UK gives one for 352 and the EU for 300. A company listed without a number can't be matched this way, so the overlap here is a minimum.

## Who came later

<figure class="plate" id="plate-2">
<p class="plate-label"><span>Days between the first and second listing</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px)" srcset="/work/sanctions-lag/lags-narrow.svg" width="320" /><img src="/work/sanctions-lag/lags.svg" alt="Three rows of dots, one for each of the US-UK, US-EU and UK-EU pairs, placed by the number of days between the two listings. Most dots sit to the right of zero, meaning the second list named in the pair was later." width="600" /></picture></div>
<figcaption>Each dot is one organisation on both lists of a pair. Dots to the right mean the second list was later.</figcaption>
<p class="source">Source: as above. Code: analysis/sanctions-lag/.</p>
</figure>

| Pair | On both | Second later | First later | Same day | Median wait when later, days |
|---|---|---|---|---|---|
| US-UK | 161 | 140 | 21 | 0 | 180 |
| US-EU | 152 | 124 | 27 | 1 | 525 |
| UK-EU | 44 | 33 | 10 | 1 | 149 |

In each pair, "second" is the list named second. In the US-UK pair, the UK listed 21 companies first. None were listed the same day.

The US was usually first. Where the EU came after the US, half of those companies waited more than 525 days, about 17 months. Where the UK came after the US, the median was 180 days. Those medians cover only companies the second list went on to add. The conclusion says what they leave out.

## When the lists grew

<figure class="plate" id="plate-3">
<p class="plate-label"><span>Organisations listed each month</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px)" srcset="/work/sanctions-lag/months-narrow.svg" width="320" /><img src="/work/sanctions-lag/months.svg" alt="Monthly bars of organisations added to the US, UK and EU lists since February 2022. The US adds them in larger batches." width="600" /></picture></div>
<figcaption>All organisations on each list, with or without a tax number.</figcaption>
<p class="source">Source: as above. Code: analysis/sanctions-lag/.</p>
</figure>

## What the US list holds

The US list is the Treasury's Specially Designated Nationals list. It covers people and companies owned or controlled by, or acting for, countries under sanctions, and groups listed under programmes that aren't tied to one country. Their assets are blocked, and US persons are generally not allowed to deal with them.<sup><a href="#s6">6</a></sup>

Of the 19,635 entries now on the list, 12,084 were first published in 2022 or later. That is 62%. Of the 10,146 organisations, 7,941 carry a registry or tax number, or 78%. A number is a far better thing to screen on than a name. The others can only be matched by name and address. Entries removed since they were added are not counted.

## Matching names across alphabets

A screening tool usually compares Latin letters, and documents don't always use them. The UK Sanctions List gives 476 of its 1,702 organisations a name in Cyrillic as well, 668 names in all, because some have more than one. That makes a test with known answers: take a Cyrillic name and see whether it finds its own entry.

Each rule adds to the one before.

1. Spell the Cyrillic out letter by letter in Latin.
2. Also drop the Russian words for the legal form, such as ООО and акционерное общество.
3. Also accept names that share 80 percent of their words, in any order.
4. Also accept names whose spelling is 85 percent alike.

<figure class="plate" id="plate-4">
<p class="plate-label"><span>Cyrillic names that found their Latin spelling</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/name-matching/plate-1-narrow.svg" width="320" height="264" /><img src="/work/name-matching/plate-1.svg" alt="Four steps of matching rules. The share of names found rises from 32.8 percent to 57 percent. The number of names that also matched another entry rises from 10 to 28." width="520" height="264" /></picture></div>
<figcaption>The wide bar is the share of names that found the right entry. The thin bar is the number of names that also matched a different one.</figcaption>
<p class="source">Source: the UK Sanctions List.<sup><a href="#s3">3</a></sup> Code: analysis/name-matching/.</p>
</figure>

Spelling alone found 32.8%. Dropping the legal forms took it to 40.1%. Word order added very little, at 40.4%. Allowing close spellings reached 57%, and it also nearly tripled the number of names that matched another entry, from 10 to 28.

<figure class="plate" id="plate-5">
<p class="plate-label"><span>Right and wrong matches at each spelling threshold</span></p>
<div class="plate-area"><img src="/work/name-matching/threshold.svg" alt="As the threshold drops from 95 to 70 percent alike, the share of right entries found rises slowly while wrong matches rise very fast." width="320" height="170" /></div>
<figcaption>Each row loosens the fourth rule. The number on the right is wrong entries returned for every 100 right ones.</figcaption>
<p class="source">Source: as above. Code: analysis/name-matching-threshold/.</p>
</figure>

I ran the last rule again at six thresholds. From 95% down to 85% alike, names found rose from 46.9% to 57% and wrong entries went from 3 to 9 for every 100 right ones. Going down to 70% found 67.8%, but 97 wrong entries came with every 100 right. A person would then read about as many false hits as true ones.

Even the loosest rules left gaps. 287 of the 668 names (43%) found nothing. For 190 of the 476 organisations (39.9%), none of their Cyrillic names found the entry. In the ones I read, the usual reason is that the listed Latin name is a translation and not a spelling. Русская медная компания is listed as Russian Copper Company. No spelling rule can get from one to the other.

## Finding listed companies from a register

A screen that finds nothing is only useful if it can find something. The US list gives a register code for 178 organisations. I fetched those records from GLEIF, 177 of them, and searched the list with the names the register holds.<sup><a href="#s5">5</a></sup> The right answer was known each time.

<figure class="plate" id="plate-6">
<p class="plate-label"><span>Listed companies found again from the register's names</span></p>
<div class="plate-area"><img src="/work/ownership-screen/control.svg" alt="Two sets of bars. With the legal name only, most listed companies are missed. With the other names the register holds, most are found exactly." width="320" height="172" /></div>
<figcaption>The same 177 companies, searched two ways.</figcaption>
<p class="source">Source: GLEIF LEI records and the US list.<sup><a href="#s5">5</a></sup><sup><a href="#s2">2</a></sup> Code: analysis/ownership-control/.</p>
</figure>

With the legal name alone, 54 matched exactly, 1 was held for review and 122 were missed. That adds up to all 177. The reason is mostly the alphabet. 114 of the legal names are not in Latin letters, and none of those matched. Of the 63 that are, 54 matched exactly, 1 was held for review and 8 were missed.

With the other names on each record, including transliterations, 161 matched exactly, 1 was held for review and 15 were still missed. That adds up to all 177. So a screen should use every name a register has. This test is also kinder than real life, because a list often copies its spelling from registers.

## What this adds up to

The US usually lists Russian companies first. The UK and EU list fewer of them, and later. Matching by name, especially across alphabets, misses many that a tax number or the list's own spelling would catch.

**The evidence supports**

- The overlap is small. 29 of 3,409 organisations are on all three lists, and 2,801 are on the US list only. That is a minimum, since the UK gives tax numbers for 352 and the EU for 300, against the US's 3,085.
- When the EU came after the US, the median wait was 525 days. When the UK came after the US, it was 180 days.
- Most current US entries are recent. 62% were first published in 2022 or later, and 78% of organisations carry an ID number.
- Cyrillic names found their own Latin entry 32.8% of the time by spelling alone and 57% with all four rules. Loosening to 70% similarity brought 97 wrong entries for every 100 right ones.
- With only legal names, 54 of 177 listed companies were found exactly (31%). With every register name, 161 were (91%).

**It does not support**

- A typical EU delay for any US-listed company. The 525 days covers only companies the EU went on to list. 2,933 organisations the US listed since 24 February 2022 have no dated EU entry with the same tax number on 14 December 2026. For them the wait is still open, or there will be none. The same holds for 2,924 on the UK list.
- That a later listing is an error. Each authority works under its own law and needs its own evidence.
- Real-world match rates. The tests use names that are known to be listed, so they are kinder than real screening.
- Legal or compliance advice.

**What I would do with it**

- Screen on identifiers first.
- Search every name a register holds, and the list's own Cyrillic names.
- Treat a US listing as a reason to watch UK and EU exposure, without forecasting it.

## Method notes

- Only entries for organisations are read. People, ships and aircraft are skipped before any name is taken, and no name is written to the outputs.
- A Russian tax number, the INN, has ten digits, and the last one is a check digit that catches most typing errors. Only numbers that pass the check are used.
- The US date is when the US first published the entry on any of its lists. For a few companies that was an earlier, narrower list, so the US can look earlier than a full block really was.
- 192 organisations on the EU list have no listing date in the file. I left them out.
- Matched pairs share a spelled name in 78% to 84% of cases. The rest differ in spelling or language, which is why I matched on numbers.
- I read the lists as published on one day. Entries removed before then are not counted.
- In the Cyrillic test, a Cyrillic name is one whose letters are mostly Cyrillic. Latin names are lowercased, accents and legal forms are removed, then compared. One spelling table was used, and passport, library and press styles differ.
- The thresholds are my own choice and were not tuned on separate data. A name that also matched another entry isn't always wrong, since related companies can share a name. Arabic, Chinese and other scripts are not tested.
- In the register test, two names of two words or more that share 80 percent of their words are held for review. Nothing is called a hit by the program alone.
- Some parties are blocked without being listed, such as a company owned by listed persons at half or more.<sup><a href="#s7">7</a></sup> So a list is not the full set of blocked parties.

## Sources

1. <span id="s1"></span>US Treasury, Office of Foreign Assets Control, [Sanctions List Service](https://sanctionslist.ofac.treas.gov/Home/SdnList), enhanced XML, accessed 2026-12-14. US government work.
2. <span id="s2"></span>US Treasury, Office of Foreign Assets Control, [SDN.CSV](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV) and [ALT.CSV](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ALT.CSV), accessed 2026-12-14.
3. <span id="s3"></span>Foreign, Commonwealth and Development Office, [UK Sanctions List](https://www.gov.uk/government/publications/the-uk-sanctions-list), accessed 2026-12-14. Open Government Licence v3.0.
4. <span id="s4"></span>European Commission, [consolidated financial sanctions list](https://data.europa.eu/data/datasets/consolidated-list-of-persons-groups-and-entities-subject-to-eu-financial-sanctions), accessed 2026-12-14. Reuse allowed with acknowledgement.
5. <span id="s5"></span>Global Legal Entity Identifier Foundation, [LEI records](https://api.gleif.org/api/v1/lei-records), accessed 2026-12-14. Licence: [CC0](https://www.gleif.org/en/meta/lei-data-terms-of-use). GLEIF does not endorse this page.
6. <span id="s6"></span>OFAC, [FAQ 18: What is an SDN?](https://ofac.treasury.gov/faqs/18), accessed 2026-12-14.
7. <span id="s7"></span>OFAC, [FAQ 91: What lists does OFAC maintain?](https://ofac.treasury.gov/faqs/91), updated 2024-08-21, accessed 2026-12-14.

Reuse: the US files are works of the US federal government, which are not subject to US copyright ([17 U.S.C. 105](https://www.law.cornell.edu/uscode/text/17/105), accessed 2026-12-14). No endorsement by the Treasury is implied.
