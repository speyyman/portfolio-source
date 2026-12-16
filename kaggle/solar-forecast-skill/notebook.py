# %% [markdown]
# # How much of a solar forecast is skill?
#
# A day-ahead forecasting study at two public solar plants: a fixed array in Arbuckle, California and a single-axis tracker in Kersey, Colorado.
# The question is how much learned models add over simple baselines, how much of that carries over to another plant, and where the forecasts break.
#
# Working paper, not peer reviewed: https://doi.org/10.5281/zenodo.23604923
# Code: https://github.com/speyyman/solar-two-sites
#
# This notebook runs the full pipeline from the public sources. It takes a few minutes and needs internet access.

# %%
import json
import os
import subprocess
import sys


def run(*command):
    subprocess.run(command, check=True)


run("git", "clone", "--depth", "1", "https://github.com/speyyman/solar-two-sites")
run(sys.executable, "-m", "pip", "install", "-q", "./solar-two-sites")

# %% [markdown]
# ## Fetch, clean, train and score
#
# The study records a checksum for every input file. Open-Meteo has since revised parts of its weather archive,
# so this run accepts the current files. Its skill figures differ from version 1 of the paper by about 0.01.

# %%
subprocess.run([sys.executable, "-m", "pipeline", "all"], cwd="solar-two-sites", check=True, env={**os.environ, "UPDATE_MANIFEST": "1"})

# %% [markdown]
# ## Skill against smart persistence
#
# Smart persistence says tomorrow's sky will be like the last one seen, adjusted for the sun's path. Skill above zero means a model beats it.
# The intervals are 95% block-bootstrap intervals.

# %%
from IPython.display import Image, display

display(Image("solar-two-sites/figures/skill.png"))

s = json.load(open("solar-two-sites/results/summary.json"))
names = {"PhysCal": "Physical model, calibrated", "Gbm": "Boosted trees, forecast weather", "GbmEra": "Boosted trees, hindsight weather", "Transfer": "Trees trained on the other plant"}
for prefix, site in (("Arb", "Arbuckle"), ("Ker", "Kersey")):
    print(site)
    for key, label in names.items():
        print(f"  {label:36} skill {s[prefix + key + 'Skill']}  ({s[prefix + key + 'Lo']} to {s[prefix + key + 'Hi']})")

# %% [markdown]
# ## Where it breaks

# %%
for name in ("monthly", "by_sky", "categories", "cases"):
    display(Image(f"solar-two-sites/figures/{name}.png"))

# %% [markdown]
# ## What the results support
#
# - A physical model with two fitted numbers does most of the work.
# - A model carried over from the other plant keeps only part of the gain.
# - The stated 80% intervals cover less than 80% of hours, so they are too narrow.
# - Several of the largest misses come from the plant itself and not from the weather forecast.
#
# Limits: two plants, neither in a cloudy humid climate, and weather taken at one grid point.
#
# **Data:** NREL PVDAQ and Open-Meteo (GFS, ECMWF, ERA5). Terms and exact queries are in DATA.md in the repository.
