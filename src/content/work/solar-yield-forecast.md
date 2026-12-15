---
title: "Solar yield capstone"
summary: "Our team capstone on solar output in Jordan, which I later re-ran: forecasts for the next hour and the next day, tested on a year the models never saw."
group: "Forecasting research"
kind: "Capstone"
status: "done"
date: "2026-10-22"
period: {"label": "Team project", "value": "2022 to 2023, re-run 14 December 2026", "short": "2022–2023"}
updated: "December 2026"
code: ["solar-capstone"]
order: 2
see: ["solar-two-sites"]
sources: []
links: [{"label":"Later study: two-site solar forecasts","href":"/research/solar-two-sites/"}]
facts: [{"k":"Status","v":"Capstone complete, re-run in December 2026"},{"k":"Team","v":"Four people, MIT ReACT"},{"k":"Built with","v":"Python, pandas, scikit-learn, Keras, statsmodels"}]
---

This was my team’s capstone at MIT ReACT. Jordan was adding a lot of solar power, and a grid has to know how much a plant will give. We worked with readings from a large solar plant in Mafraq, Jordan, and built models that turn weather readings into electricity output.

## The data

The readings came every ten minutes, from 2019 to 2022. One set recorded the electricity the plant produced. The other recorded sunlight on the panels, air and panel temperature, the curtailment setpoint and plant availability. We matched the two by time, kept the daytime rows and dropped rows with missing values.

## What we tried

We started with linear regression, one year at a time and then on several years together. Then we trained a small neural network. We also tried a time series approach that removes the daily and monthly patterns and models what is left.

The team's notebooks scored R² from 0.41 to 0.95 on randomly picked test rows, with different inputs per row, so I don't compare them with what follows.

The neural network barely beat the straight line. These tests also had weak spots. Test rows were picked at random, there was no simple method to compare against, and the hourly and daily forecasts we wanted were never built.

## Finishing it

On 14 December 2026, three years after the capstone, I re-ran it from the raw readings. I trained on 2019 to 2021 and tested on January to October 2022, which the models never saw. I also threw out readings of output and sunlight that cannot be real. The files also hold 9,550 air temperatures from 2019 that cannot be real. No model here uses air temperature, so those don't affect the results. Errors below are the root mean square error as a share of the plant's 51 MW rating, in daylight. Lower is better.

### Output from the same moment's weather

| Method | Error | R² |
|---|---|---|
| Simple physical estimate | 16.0% | 0.76 |
| Linear regression | 15.2% | 0.78 |
| Boosted trees | 15.2% | 0.78 |

The physical estimate takes output as proportional to sunlight, minus a little for hot panels. The trained models beat it by only about 5%. These scores are lower than the team's, but the rows and the cleaning differ, so the two sets don't compare directly.

### The next hour

| Method | Error | R² |
|---|---|---|
| Same as the last hour | 21.4% | 0.57 |
| Last hour, adjusted for the time of day | 12.6% | 0.85 |
| Boosted trees | 9.8% | 0.91 |

This is where a model earns its place. It cuts the error of the better simple method by 22%.

### The next day

| Method | Error | R² |
|---|---|---|
| Same hour yesterday | 21.3% | 0.57 |
| Average of the past week at that hour | 17.8% | 0.70 |
| Boosted trees | 16.9% | 0.73 |

A day ahead, the model is only 5% better than the past week's average. Past readings say little about tomorrow's clouds. A day-ahead forecast needs a weather forecast. My [two-site study](/research/solar-two-sites/) does that, at two other plants.

## What this adds up to

On a year the models never saw, the next-hour model earns its place and the day-ahead one barely does. The same-moment models do only a little better than a simple physical estimate.

**The evidence supports**

- Next hour: boosted trees cut the error of the better simple method by 22%, from 12.6% to 9.8% of the plant's rating.
- Same moment: trained models beat the physical estimate by about 5%, from 16.0% to 15.2%.
- Day ahead: the model is only 5% better than the past week's average, from 17.8% to 16.9%.

**It does not support**

- Other plants or other years. This is one plant and one test year that stops in October.
- A real-use forecast for the next hour, since I kept hours where the measured sunlight in that hour was above 20 W/m², which a forecaster wouldn't know yet.
- Any effect on the grid. That needs data about the grid itself.
- A rerun by readers, since the raw plant data isn't mine to publish.
- A long range estimate for investors, which we also wanted. Four years of readings are too few.

**What I would do with it**

- Add a weather forecast for day-ahead use, as the two-site study does.

## My part

We were four people from three countries, working online. I took on much of the data preparation and the forecasting models. Later I ran a separate study of my own, on two public plants in California and Colorado. It shares no code or data with the capstone. The [study page](/research/solar-two-sites/) has the working paper and an essay on its worst forecast days.
