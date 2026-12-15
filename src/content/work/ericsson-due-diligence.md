---
title: "Ericsson: a public-filings review"
summary: "What Ericsson's filings and the US Justice Department's releases show: eleven years of results, two US bribery resolutions, what is still open, and a sanctions check of its registered subsidiaries. Filings only. This isn't legal or investment advice."
group: "Sanctions and due diligence"
kind: "Desk review"
status: "done"
date: "2026-12-14"
period: {"label": "Covers", "value": "fiscal 2015 to 2025, US cases 2019 to 2024", "short": "2015–2025"}
updated: "December 2026"
downloaded: "2026-12-14"
code: ["ericsson-due-diligence", "ericsson-ratios", "ownership-screen", "ownership-control"]
order: 1
see: ["sanctions-lag"]
plates: 4
sources: ["SEC XBRL company facts for Ericsson and Nokia", "SEC filing list", "Form 20-F for 2025", "US Department of Justice releases", "GLEIF LEI records", "OFAC SDN and alias files", "UK Sanctions List", "UN Security Council Consolidated List", "EU Consolidated Financial Sanctions List"]
stats: [{"k": "additional US criminal penalty after the 2019 agreement was breached, 2023", "v": "$206,728,848"}, {"k": "matters the 2025 annual report lists as open", "v": "4"}, {"k": "shareholders suing in Sweden", "v": "93"}, {"k": "peak revenue, 2022 (SEK billion)", "v": "271.5"}]
facts: [{"k":"Subject","v":"Telefonaktiebolaget LM Ericsson"},{"k":"Coverage","v":"Fiscal 2015 to 2025"},{"k":"Screened","v":"Organisation names only, no people"},{"k":"Built with","v":"Python standard library; SVG written by the script"}]
---

I picked Ericsson to see what public filings and press releases can tell you on their own. The company is Telefonaktiebolaget LM Ericsson, which the US Department of Justice describes as a multinational telecommunications company headquartered in Stockholm.<sup><a href="#s3">3</a></sup> Below is what its filing data, its latest annual report and the department's releases show. This isn't legal or investment advice.

## Scope

**What I read**

- SEC company facts and the filing list.
- The 2025 annual report.
- The Justice Department's releases.
- GLEIF records.
- Four sanctions lists.

**What I didn't check**

- Court dockets. I used the annual report's own account of the suits.
- Who owns the shares.
- Who sits on the board.
- Press coverage.

**In short.** Ericsson has two US criminal resolutions on record, from 2019 and 2023. Its 2025 annual report lists four matters as still open. The 40 subsidiaries in the public register don't match four sanctions lists by name, and that check has limits.

## Size and results

Revenue was SEK 246.9 billion in fiscal 2015 and SEK 236.7 billion in 2025. Revenue was highest in 2022, at SEK 271.5 billion.<sup><a href="#s1">1</a></sup> The company made a loss in 2017 (SEK 32.4 billion), 2018 (SEK 6.3 billion) and 2023 (SEK 26.1 billion). It made a profit of SEK 0.4 billion in 2024 and SEK 28.7 billion in 2025.<sup><a href="#s1">1</a></sup>

<figure class="plate" id="plate-1">
<p class="plate-label"><span>Revenue and net result, fiscal years 2015-2025 (SEK bn)</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/ericsson-due-diligence/plate-1-narrow.svg" width="320" height="400" /><img src="/work/ericsson-due-diligence/plate-1.svg" alt="Paired bars per fiscal year from 2015 to 2025. Revenue stays between about 200 and 270 billion kronor. The net result falls below zero in 2017, 2018 and 2023." width="520" height="360" /></picture></div>
<figcaption>Revenue beside the net result for each year. Bars below the zero line are losses.</figcaption>
<p class="source">Source: SEC XBRL company facts. Code: analysis/ericsson-due-diligence/.</p>
</figure>

Cash and cash equivalents were SEK 40.2 billion at the end of 2015. They reached SEK 54.0 billion at the end of 2021, fell to SEK 35.2 billion at the end of 2023 and stood at SEK 43.9 billion at the end of 2025.<sup><a href="#s1">1</a></sup>

<figure class="plate" id="plate-2">
<p class="plate-label"><span>Cash and cash equivalents at year end (SEK bn)</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px), (min-width: 768px) and (max-width: 859px)" srcset="/work/ericsson-due-diligence/plate-2-narrow.svg" width="320" height="292" /><img src="/work/ericsson-due-diligence/plate-2.svg" alt="Chart of cash and cash equivalents at each year end from 2015 to 2025, in billions of kronor. The high point is 2021 and the low point 2023." width="520" height="280" /></picture></div>
<figcaption>Year-end balances only. The line says nothing about movements within a year.</figcaption>
<p class="source">Source: SEC XBRL company facts. Code: analysis/ericsson-due-diligence/.</p>
</figure>

## US resolutions

### 2019: deferred prosecution agreement

On 6 December 2019 the department announced that Ericsson had entered into a deferred prosecution agreement, and that a subsidiary, Ericsson Egypt Ltd, had pleaded guilty to one count of conspiring to violate the anti-bribery provisions of the Foreign Corrupt Practices Act.<sup><a href="#s3">3</a></sup> According to the release, the company admitted that from 2000 to 2016 it conspired with others to violate that Act: it paid bribes, falsified books and records and failed to put reasonable internal accounting controls in place. The release says third parties and consultants were used to make bribe payments or manage off-the-books funds, and that the resolutions cover conduct in Djibouti, China, Vietnam, Indonesia and Kuwait.<sup><a href="#s3">3</a></sup>

The criminal penalty was $520,650,432, and the company agreed to an independent compliance monitor for three years.<sup><a href="#s3">3</a></sup> In a related civil matter it agreed to pay the Securities and Exchange Commission $539,920,000 in disgorgement and prejudgment interest. The release from the US Attorney's Office gives the total of the two as $1,060,570,432.<sup><a href="#s4">4</a></sup>

### 2023: breach and plea agreement

On 2 March 2023 the department announced that Ericsson had agreed to plead guilty after breaching the 2019 agreement by violating its cooperation and disclosure provisions.<sup><a href="#s5">5</a></sup> The release says the company did not truthfully disclose all information and evidence about the Djibouti and China schemes and other potential violations. It also says the company did not promptly report evidence and allegations about its business activities in Iraq that may constitute a violation of the Act.<sup><a href="#s5">5</a></sup>

Under the plea agreement the company would plead guilty to the two charges deferred in 2019, pay an additional criminal penalty of $206,728,848, serve probation through June 2024 and extend the monitor by one year. The release states that the court still had to accept the agreement.<sup><a href="#s5">5</a></sup>

<figure class="plate" id="plate-3">
<p class="plate-label"><span>Two US resolutions</span></p>
<div class="plate-area"><img src="/work/ericsson-due-diligence/plate-3.svg" alt="Timeline. December 2019, deferred prosecution agreement: criminal penalty 520,650,432 dollars, payment to the SEC 539,920,000 dollars, stated total 1,060,570,432 dollars. March 2023, plea agreement after breach: additional criminal penalty 206,728,848 dollars." width="360" height="342" /></div>
<figcaption>Amounts exactly as the releases state them. No total across the two dates is computed here.</figcaption>
<p class="source">Source: US Department of Justice releases of <a href="https://www.justice.gov/usao-sdny/pr/ericsson-agrees-pay-more-1-billion-resolve-foreign-corrupt-practices-act-case">December 2019</a> and <a href="https://www.justice.gov/archives/opa/pr/ericsson-plead-guilty-and-pay-over-206m-following-breach-2019-fcpa-deferred-prosecution">March 2023</a>. Public domain.</p>
</figure>

## What happened next

The releases stop in March 2023. The court record and the company's own reports carry the story on.

| When | What |
|---|---|
| December 2019 | Deferred prosecution agreement.<sup><a href="#s3">3</a></sup> |
| February 2022 | Ericsson says publicly that it had investigated conduct in Iraq in 2019.<sup><a href="#s6">6</a></sup> |
| August 2022 | First US civil suit under the Anti-Terrorism Act.<sup><a href="#s6">6</a></sup> |
| 21 March 2023 | Ericsson pleads guilty to the charges deferred in 2019.<sup><a href="#s7">7</a></sup> |
| August 2023 | Shareholder suits begin in a Swedish district court.<sup><a href="#s6">6</a></sup> |
| February 2024 | Second US suit under the Anti-Terrorism Act.<sup><a href="#s6">6</a></sup> |
| 2 June 2024 | The monitorship and the plea agreement end.<sup><a href="#s8">8</a></sup><sup><a href="#s9">9</a></sup> |
| November 2025 | Third US suit under the Anti-Terrorism Act.<sup><a href="#s6">6</a></sup> |

## What is still open

The annual report for 2025 was filed on 12 March 2026.<sup><a href="#s2">2</a></sup> It lists these as unresolved:<sup><a href="#s6">6</a></sup>

- The Justice Department's investigation into matters in the 2019 Iraq report. The company says it is cooperating, and that it expects no firm conclusion until the investigation is done.
- Three US civil suits under the Anti-Terrorism Act. The second and third are on hold until the court rules on motions to dismiss the first.
- Suits in Sweden by 93 shareholders, mostly about what was disclosed on the Iraq report.
- An antitrust investigation by China's market regulator into patent licensing, open since April 2019.

A lawsuit is a claim. None of these suits had been decided on its merits, and the company says it is defending them.

## Why two of the losses happened

The loss of 2023 goes with a write-down of SEK 31.9 billion of goodwill from buying Vonage. In 2024 a further SEK 14.7 billion of Vonage intangibles and goodwill was written down.<sup><a href="#s6">6</a></sup> I didn't read the reports for 2017 and 2018, so I don't say what drove those losses.

## Beside Nokia

Totals don't say much without a comparison, so I set four measures beside Nokia's. Both companies sell mobile network equipment and both file with the SEC. I compare shares of revenue only, so no currency is converted.<sup><a href="#s10">10</a></sup>

<figure class="plate" id="plate-4">
<p class="plate-label"><span>Ericsson and Nokia, four measures as a share of revenue</span></p>
<div class="plate-area"><picture><source media="(max-width: 599px)" srcset="/work/ericsson-due-diligence/ratios-narrow.svg" width="320" height="786" /><img src="/work/ericsson-due-diligence/ratios.svg" alt="Four line charts from 2015 to 2025 comparing Ericsson and Nokia: gross margin, research spending, operating margin and operating cash flow, each as a share of revenue." width="600" height="406" /></picture></div>
<figcaption>Gross margin, research and development, operating margin and operating cash flow.</figcaption>
<p class="source">Source: SEC XBRL company facts for both companies. Code: analysis/ericsson-ratios/.</p>
</figure>

- Ericsson's gross margin was lowest in 2017, at 23.3%. By 2025 it was 47.6%, against Nokia's 43.5%.
- Ericsson's gross margin was below Nokia's from 2015 to 2018 and again from 2022 to 2024.
- In 2025 Ericsson's operating margin was 16.3% and Nokia's was 4.4%.
- Nokia spent the larger share on research in 2025: 24.4% against 20.6%.
- Ericsson's operating cash flow was thinnest in 2023, at 2.7% of revenue.

The two companies don't sell the same mix, and each decides what counts as a cost of sales. So the gap between them is a place to start asking, and no more than that.

## The companies under it

I took the companies a public register places under Ericsson and checked their names against four sanctions lists. The register is the Legal Entity Identifier register, open data from GLEIF.<sup><a href="#s11">11</a></sup> A company with an identifier can report who its parent is. The register shows 40 companies under Ericsson, in 29 countries. 29 of them are direct children. The United States has 4, the United Kingdom 3 and Sweden 3.

This isn't Ericsson's full list of subsidiaries. It only holds companies that have an identifier and have named Ericsson as parent. It isn't all current either. 31 of the 40 registrations have lapsed, which means nobody has renewed them.

One, Ericsson Corporation JSC, is registered in Russia, a market Ericsson's annual report says it has left.<sup><a href="#s6">6</a></sup> Its identifier registration has lapsed. That says nobody renewed the record. It doesn't say whether the company still exists.

### The lists

| List | Organisations | Names, with aliases |
|---|---|---|
| US Treasury, OFAC SDN<sup><a href="#s12">12</a></sup> | 10,146 | 21,527 |
| UK Sanctions List<sup><a href="#s13">13</a></sup> | 1,702 | 4,723 |
| UN Security Council<sup><a href="#s14">14</a></sup> | 275 | 879 |
| EU financial sanctions<sup><a href="#s15">15</a></sup> | 1,850 | 14,537 |

I read only the entries for organisations. People, ships and aircraft are skipped before any name is taken. That leaves 41,663 names to compare.

### How a match is decided

1. Both names are lowercased, accents are removed and words like Ltd, AB or GmbH are dropped.
2. If what is left is the same, it is an exact match.
3. If two names of two words or more share 80 percent of their words, the pair is held for a person to review.
4. The program calls nothing a hit by itself.

To test the matcher, the checks take a real name from each list, change its style and confirm that it comes back.

### What came back

No exact matches and nothing to review, across 41 companies: Ericsson and the 40 under it, against all four lists.

Strict matching can miss things. So I also searched every listed organisation name for the words "ericsson", "vonage" and "iconectiv". None appears. As a check on my own reading of the files, 270 UK entries for organisations carry a UN reference number, and I found 268 of those numbers in the UN file.

How often this kind of matching finds a company that is listed is tested on [the sanctions lists page](/work/sanctions-lag/#finding-listed-companies-from-a-register).

## What this adds up to

Ericsson has two US criminal resolutions on record, from 2019 and 2023. In the second, the Justice Department said the company had breached the first. The company's own 2025 annual report lists four matters as still open. Its subsidiaries in the public register don't match four sanctions lists by name.

**The evidence supports**

- According to the 2019 releases, a criminal penalty of $520,650,432 and $539,920,000 to the SEC, with a stated total of $1,060,570,432.
- According to the March 2023 release, a plea after breach, adding $206,728,848. The company says the monitorship and the plea agreement ended on 2 June 2024.
- Open, per the company: the Justice Department's investigation into matters in its 2019 Iraq report, three US suits under the Anti-Terrorism Act, suits by 93 shareholders in Sweden, and China's antitrust investigation, open since April 2019.
- According to the filings, revenue was SEK 236.7 billion in 2025 against a peak of SEK 271.5 billion in 2022. There were losses in 2017, 2018 and 2023. The 2023 loss goes with a SEK 31.9 billion Vonage goodwill write-down, and a further SEK 14.7 billion was written down in 2024. The 2025 operating margin was 16.3%, against Nokia's 4.4%.
- The screen covers 40 subsidiaries in the register and found no name match. The registration of the Russian one has lapsed.

**It does not support**

- Any finding that misconduct continues, or any view on the open suits. The company says none has been decided on its merits and that it is defending them.
- Sanctions clearance. The screen compares names only, applies no ownership rules and covers only companies in the register. A company can be blocked without being listed ([OFAC FAQ 91](https://ofac.treasury.gov/faqs/91)). Joint ventures, minority holdings and people are not screened.
- Anything about owners, directors, court dockets or press coverage, which I didn't check.
- Anything about the lists after 14 December 2026. They change often.

**What I would do with it**

- A full review would add court dockets, beneficial ownership and the board, and press in several languages.
- Watch the Justice Department's Iraq investigation and the rulings on the motions to dismiss.
- Run the screen again before relying on it.

## Method notes

- Figures are the `Revenue`, `ProfitLoss` and `CashAndCashEquivalents` facts in the `ifrs-full` taxonomy, taken from 20-F and 20-F/A filings, in SEK. `ProfitLoss` is shown as the net result.
- Where later filings give a different value for a year, the latest filed value is used. This changes some early years.
- Each value keeps its accession number in `out/financials.json`. Values are rounded to one decimal in billions. No currency conversion is made.
- The release text comes from the Justice Department's [press release API](https://www.justice.gov/developer/api-documentation/api_v1).
- Facts from the annual report are tied to a phrase that the build script must find in the filing.
- I don't use remarks quoted from officials, and I don't name any individual.
- The screen reads only entries for organisations. Its counts come from `analysis/ownership-screen/out/`, and the page's numbers are checked against that folder.

## Sources

1. <span id="s1"></span>US Securities and Exchange Commission, [XBRL company facts for CIK 0000717826](https://data.sec.gov/api/xbrl/companyfacts/CIK0000717826.json), accessed 2026-12-14. Values as reported by the company in its filings.
2. <span id="s2"></span>US Securities and Exchange Commission, [filing list for CIK 0000717826](https://data.sec.gov/submissions/CIK0000717826.json), accessed 2026-12-14.
3. <span id="s3"></span>US Department of Justice, Office of Public Affairs, [Ericsson agrees to pay over $1 billion to resolve FCPA case](https://www.justice.gov/archives/opa/pr/ericsson-agrees-pay-over-1-billion-resolve-fcpa-case), 6 December 2019, accessed 2026-12-14.
4. <span id="s4"></span>US Attorney's Office, Southern District of New York, [Ericsson agrees to pay more than $1 billion to resolve Foreign Corrupt Practices Act case](https://www.justice.gov/usao-sdny/pr/ericsson-agrees-pay-more-1-billion-resolve-foreign-corrupt-practices-act-case), 6 December 2019, accessed 2026-12-14.
5. <span id="s5"></span>US Department of Justice, Office of Public Affairs, [Ericsson to plead guilty and pay over $206M following breach of 2019 FCPA deferred prosecution agreement](https://www.justice.gov/archives/opa/pr/ericsson-plead-guilty-and-pay-over-206m-following-breach-2019-fcpa-deferred-prosecution), 2 March 2023, accessed 2026-12-14.
6. <span id="s6"></span>Telefonaktiebolaget LM Ericsson, [annual report on Form 20-F for 2025](https://www.sec.gov/Archives/edgar/data/717826/000119312526104149/d948057dex151.htm) (exhibit 15.1), filed 12 March 2026, accessed 2026-12-14.
7. <span id="s7"></span>US Department of Justice, Criminal Division, [United States v. Telefonaktiebolaget LM Ericsson](https://www.justice.gov/criminal/criminal-fraud/fcpa/cases/telefonaktiebolaget-lm-ericsson), case page, accessed 2026-12-14.
8. <span id="s8"></span>Ericsson, [Ericsson announces conclusion of Monitorship](https://www.ericsson.com/en/press-releases/2024/6/ericsson-announces-conclusion-of-monitorship), 3 June 2024, accessed 2026-12-14.
9. <span id="s9"></span>Ericsson, [report for the third quarter of 2024 on Form 6-K](https://www.sec.gov/Archives/edgar/data/717826/000119312524237284/d840682d6k.htm), 15 October 2024, accessed 2026-12-14.
10. <span id="s10"></span>US Securities and Exchange Commission, [XBRL company facts for Nokia, CIK 0000924613](https://data.sec.gov/api/xbrl/companyfacts/CIK0000924613.json), accessed 2026-12-14.
11. <span id="s11"></span>Global Legal Entity Identifier Foundation, [LEI record and reported children of Telefonaktiebolaget LM Ericsson](https://api.gleif.org/api/v1/lei-records/549300W9JLPW15XIFM52), accessed 2026-12-14. Licence: [CC0](https://www.gleif.org/en/meta/lei-data-terms-of-use). GLEIF does not endorse this page.
12. <span id="s12"></span>US Treasury, Office of Foreign Assets Control, [SDN.CSV](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV) and [ALT.CSV](https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ALT.CSV), accessed 2026-12-14.
13. <span id="s13"></span>Foreign, Commonwealth and Development Office, [The UK Sanctions List](https://www.gov.uk/government/publications/the-uk-sanctions-list), accessed 2026-12-14. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
14. <span id="s14"></span>United Nations Security Council, [Consolidated List](https://scsanctions.un.org/resources/xml/en/consolidated.xml), accessed 2026-12-14.
15. <span id="s15"></span>European Commission, [Consolidated Financial Sanctions List](https://data.europa.eu/data/datasets/consolidated-list-of-persons-groups-and-entities-subject-to-eu-financial-sanctions), accessed 2026-12-14.

Copyright: the department's [legal policies page](https://www.justice.gov/legalpolicies) (accessed 2026-12-14) says that, unless otherwise indicated, information on its websites "is in the public domain".
