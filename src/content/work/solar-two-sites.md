---
title: "How much of a solar forecast is skill?"
summary: "A day-ahead study at two public solar plants: what machine-learning models add over simple baselines, how much of that carries over to another plant, and where it breaks."
description: "Working paper. Day-ahead PV forecasts at two public plants from archived weather forecasts: learned models beat smart persistence by about a quarter, and many of the largest misses were not weather-forecast errors at all."
group: "Forecasting research"
kind: "Working paper"
status: "done"
date: "2026-10-23"
period: {"label": "Covers", "value": "plants scored July 2024 to December 2025", "short": "2024–2025"}
updated: "December 2026"
order: 1
path: "/research/solar-two-sites/"
see: ["solar-yield-forecast"]
sources: ["NREL PVDAQ","Open-Meteo (GFS, ECMWF)","ERA5"]
links: [{"label":"PDF","href":"/research/solar-two-sites/solar-two-sites-v1.pdf"},{"label":"Code","href":"https://github.com/speyyman/solar-two-sites"},{"label":"Zenodo","href":"https://doi.org/10.5281/zenodo.23604923"}]
facts: [{"k":"Status","v":"Working paper, version 1.0, not peer reviewed"},{"k":"Author","v":"Saeed Peyman, independent researcher"},{"k":"DOI","v":"10.5281/zenodo.23604923"}]
citation: {"title":"How much of a solar forecast is skill? A two-site day-ahead study with public data","version":"1.0","doi":"10.5281/zenodo.23604923","pdf":"/research/solar-two-sites/solar-two-sites-v1.pdf"}
---

My team capstone left me with more questions. How much of a solar forecast is real skill, how much depends on the place, and where does it stop working? I ran this study to find out.

## Abstract

A solar plant makes power only when the weather allows, so the people who run the grid rely on forecasts, made a day ahead, of how much each plant will produce in every hour of the next day. These forecasts are usually reported as one error number for one plant. This study asks how much of that number is skill, how much depends on the place, and where the skill runs out.

It uses two public plants from NREL’s PVDAQ archive in contrasting climates: an 893 kW fixed array in Arbuckle, California and a 4,738 kW single-axis tracker in Kersey, Colorado. The weather inputs are forecasts as they were issued a day ahead (GFS and ECMWF, archived by Open-Meteo), with the ERA5 reanalysis as hindsight. Every forecaster is scored on the same daytime hours with a monthly rolling origin: 6,009 hours over 549 days at Arbuckle and 3,078 hours over 298 days at Kersey.

Against smart persistence, gradient-boosted trees on GFS forecasts reach a skill of +0.25 at Arbuckle and +0.22 at Kersey. A physical model with two fitted numbers gets most of the way there, and at Kersey the trees add nothing measurable over it. Hindsight weather from the reanalysis adds little at Arbuckle and lifts skill at Kersey from +0.22 to +0.29. A model trained on the other plant keeps less than half the gain at Arbuckle. Read one by one, many of the largest misses are not weather-forecast errors at all.

## The study

<table class="facts"><tbody>
<tr><th scope="row">Plants</th><td>Arbuckle, CA (PVDAQ 2107): 893 kW DC, fixed, 25° tilt. Kersey, CO (PVDAQ 9068): 4,738 kW DC, single-axis tracker.</td></tr>
<tr><th scope="row">Weather</th><td>Day-ahead GFS (primary) and ECMWF IFS, each value issued 24 hours ahead. ERA5 reanalysis as hindsight.</td></tr>
<tr><th scope="row">Scored</th><td>Arbuckle 2024-07-01 to 2025-12-31, Kersey 2024-07-01 to 2025-04-29. Daytime hours only.</td></tr>
<tr><th scope="row">Baselines</th><td>Persistence (tomorrow repeats today), smart persistence (today’s cloudiness applied to tomorrow’s clear-sky output), and a pvlib physical model from the plant metadata.</td></tr>
<tr><th scope="row">Models</th><td>Calibrated physical model, LightGBM point and quantile trees, and a model trained on the other plant.</td></tr>
<tr><th scope="row">Tested on</th><td>Each month, by models trained only on earlier months. Intervals from a block bootstrap of whole weeks.</td></tr>
</tbody></table>

## Results

Errors are root-mean-square errors as fractions of each plant’s AC rating, so 0.2 means a typical miss of roughly a fifth of the plant’s full output. Skill is the share of the baseline’s error a forecaster removes: zero is no better than the baseline, one is perfect.

<figure class="plate" id="plate-1">
<p class="plate-label"><span>Skill against smart persistence</span></p>
<div class="plate-area box"><a href="/research/solar-two-sites/skill.svg"><img src="/research/solar-two-sites/skill.svg" alt="Dot-and-whisker chart of skill against smart persistence for seven forecasters at Arbuckle and Kersey. Boosted trees on GFS reach +0.25 and +0.22; persistence is below zero at both sites." width="520" height="211" loading="lazy" /></a></div>
<figcaption>Skill against smart persistence, with 95% block-bootstrap intervals. One is perfect, zero is no better than the baseline.</figcaption>
</figure>

<table>
<thead><tr><th scope="col">Forecaster</th><th scope="col">Arbuckle</th><th scope="col">Kersey</th></tr></thead>
<tbody>
<tr><th scope="row">Smart persistence, normalised RMSE (the baseline)</th><td>0.194</td><td>0.232</td></tr>
<tr><th scope="row">Physical model from plant metadata, skill</th><td>+0.08</td><td>+0.11</td></tr>
<tr><th scope="row">Physical model with a fitted scale and offset, skill</th><td>+0.19</td><td>+0.21</td></tr>
<tr><th scope="row">Boosted trees, skill (95% interval)</th><td>+0.25 (+0.20 to +0.29)</td><td>+0.22 (+0.14 to +0.29)</td></tr>
<tr><th scope="row">Trees given the weather that happened, skill</th><td>+0.26</td><td>+0.29</td></tr>
<tr><th scope="row">Trees trained at the other plant, skill</th><td>+0.10</td><td>+0.16</td></tr>
<tr><th scope="row">Share of hours inside the nominal 80% interval</th><td>59%</td><td>65%</td></tr>
</tbody></table>

## What the learning adds

Most of the skill comes from physics and two fitted numbers. Against the calibrated physical model, the trees are measurably better at Arbuckle and not measurably different at Kersey.

Better weather would help Kersey somewhat and Arbuckle hardly at all. Giving the trees the reanalysis, the weather that actually happened, lifts skill from +0.25 to +0.26 at Arbuckle and from +0.22 to +0.29 at Kersey. Most of what is left is in how weather becomes power at each plant, in local conditions no grid model resolves, and in the plants themselves.

What does not travel is the relation between one site’s forecasts and one plant’s behaviour. Trained at the other plant, the trees keep less than half their gain at Arbuckle and about three quarters at Kersey. That part of the result is about one place.

<figure class="plate" id="plate-2">
<p class="plate-label"><span>Error by clearness of the day</span></p>
<div class="plate-area box"><a href="/research/solar-two-sites/by_sky.svg"><img src="/research/solar-two-sites/by_sky.svg" alt="Error by the day’s measured clearness at both plants. Every forecaster is best on clear days and worst on overcast ones." width="514" height="181" loading="lazy" /></a></div>
<figcaption>Error by how clear the day turned out to be. The classes use the outcome, so they say where error falls, not what a forecaster could know.</figcaption>
</figure>

## Where it is easy

Arbuckle’s summers are easy for everything: from June to August the baseline’s error is 0.121 and the trees reach only +0.13. Winter and spring are where forecasting pays, at +0.27 and +0.28. Kersey’s record holds one of each season, and two of them are partial. Its strongest is spring (+0.35, March and April 2025 only) and its weakest is autumn (+0.05).

<figure class="plate" id="plate-3">
<p class="plate-label"><span>Error month by month</span></p>
<div class="plate-area box"><a href="/research/solar-two-sites/monthly.svg"><img src="/research/solar-two-sites/monthly.svg" alt="Monthly error for smart persistence, the calibrated physical model and the boosted trees. Arbuckle’s summers are low for all three. Arbuckle’s error rises again from mid-2025." width="513" height="175" loading="lazy" /></a></div>
<figcaption>Monthly error for the baseline, the calibrated physical model and the boosted trees, all on GFS forecasts.</figcaption>
</figure>

## Where it failed

The worst tenth of days carries a quarter of all absolute error at both plants. Sorted by fixed rules, many of the biggest misses are not errors of the weather forecast. Some are the plant, such as zero output on two clear days and an inverter off for a week. Some are unclear, such as a summer of clear, dry days at reduced output, which could be equipment, soiling or smoke. Some are weather that no source saw, including still winter days that look like fog. Days on which the forecast was wrong and the reanalysis right are a minority. Leaving out the days a forecast-free rule flags as plant anomalies raises the trees’ skill to +0.29 at Arbuckle and +0.25 at Kersey.

I read those days one at a time in [Where the forecast failed](/writing/where-the-forecast-failed/).

## What this adds up to

A physical model with two fitted numbers gets most of the skill. Boosted trees add a little at Arbuckle (+0.25 against +0.19) and nothing I could measure at Kersey. The rest of the error is mostly in how weather becomes power at one plant, and in the plants themselves.

**The evidence supports**

- Boosted trees beat smart persistence by about a quarter at both plants: +0.25 and +0.22.
- Better weather would help Kersey (+0.22 to +0.29) and hardly Arbuckle (+0.25 to +0.26).
- A model trained at the other plant keeps less than half its gain at Arbuckle.
- The nominal 80% intervals held 59% and 65% of hours, so they are too narrow.
- Many of the worst days were plant problems. Leaving out the days flagged as plant anomalies raises skill to +0.29 and +0.25.

**It does not support**

- Any claim about cloudy or humid climates, since neither plant is one.
- Diagnoses of plant faults. I had no maintenance logs, so the failure categories are descriptions.
- Tuned performance, since I fixed the hyperparameters in advance.

**What I would do with it**

- Score a forecast against smart persistence and a calibrated physical model, not against persistence alone.
- Check the plant data before blaming the weather forecast.
- Recalibrate the intervals before anyone relies on them.

## Limitations

I used two plants, and neither is a cloudy, humid site. They were the public plants I found with data in the years the forecast archive covers. Kersey has 16 months, ten of them scored. The first test month has about five and a half months of training history. Weather is hourly at a single grid point. Plant faults are inferred from power, power factor and weather. Without maintenance logs the failure categories are descriptions, not diagnoses. Hyperparameters were fixed in advance and not tuned.

This is a new, independent study of my own. My earlier [team capstone on solar yield](/work/solar-yield-forecast/) prompted it, and it shares no code, data or analysis with that work.

## Read and reuse

The whole study reruns from one command, from the raw downloads to every number in the paper. All data are public, and the sources and licences are listed in the repository.

[Download the PDF](/research/solar-two-sites/solar-two-sites-v1.pdf) · [Code and data pipeline](https://github.com/speyyman/solar-two-sites) · [Archived record on Zenodo](https://doi.org/10.5281/zenodo.23604923)

## How to cite

```text
Peyman, S. (2026). How much of a solar forecast is skill? A two-site day-ahead study with public data. Working paper, version 1.0. Zenodo. https://doi.org/10.5281/zenodo.23604923
```

## BibTeX

```bibtex
@techreport{peyman2026solar,
  author      = {Peyman, Saeed},
  title       = {How much of a solar forecast is skill? A two-site day-ahead study with public data},
  institution = {Independent researcher},
  type        = {Working paper},
  number      = {Version 1.0},
  year        = {2026},
  doi         = {10.5281/zenodo.23604923},
  url         = {https://doi.org/10.5281/zenodo.23604923}
}
```
