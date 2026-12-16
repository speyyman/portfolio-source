# %% [markdown]
# # Sudan: recorded violence, and how death counts change
#
# Two questions, both answered from the Uppsala Conflict Data Program (UCDP).
#
# 1. What does UCDP record for Sudan since the war began on 15 April 2023?
# 2. UCDP publishes preliminary monthly files before the final yearly dataset. How far was the 2025 first count from the final one?
#
# The figures are recorded direct deaths in organised violence. Deaths from hunger and disease are outside the definition.
# The notebook downloads the files from UCDP when it runs.

# %%
import csv
import io
import urllib.request
import zipfile

import matplotlib.pyplot as plt
import pandas as pd

BASE = "https://ucdp.uu.se/downloads/"
MONTHS_2025 = ["GEDEvent_v25_01_25_09.csv", "GEDEvent_v25_0_10.csv", "GEDEvent_v25_0_11.csv", "GEDEvent_v25_0_12.csv"]
COLUMNS = ["id", "year", "country", "country_id", "type_of_violence", "adm_1", "date_start", "best", "low", "high"]
csv.field_size_limit(10_000_000)


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "research-notebook/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def table(handle):
    rows = [{c: r[c] for c in COLUMNS} for r in csv.DictReader(handle)]
    frame = pd.DataFrame(rows)
    for c in ("year", "best", "low", "high"):
        frame[c] = frame[c].astype(int)
    return frame


archive = zipfile.ZipFile(io.BytesIO(get(BASE + "ged/ged261-csv.zip")))
with archive.open(archive.namelist()[0]) as handle:
    final = table(io.TextIOWrapper(handle, encoding="utf-8-sig", newline=""))
print(f"Final dataset GED 26.1: {len(final):,} events")

# %% [markdown]
# ## Sudan, year by year
#
# Bars are the best estimate. Lines run from the low to the high estimate.

# %%
sudan = final[final.country_id == "625"]
yearly = sudan.groupby("year")[["best", "low", "high"]].sum()

fig, ax = plt.subplots(figsize=(10, 4.5))
ax.bar(yearly.index, yearly.best, color="#2f6f7a")
ax.vlines(yearly.index, yearly.low, yearly.high, color="black", linewidth=1)
ax.set_title("Sudan: recorded deaths in organised violence per year")
ax.set_ylabel("deaths")
plt.show()
yearly.tail(8)

# %% [markdown]
# ## Since 15 April 2023

# %%
war = sudan[sudan.date_start.str[:10] >= "2023-04-15"]
totals = war[["best", "low", "high"]].sum()
print(f"Events: {len(war):,}")
print(f"Deaths, best estimate: {totals.best:,} (range {totals.low:,} to {totals.high:,})")

two_largest = war.nlargest(2, "best")
print(f"Share of the best estimate in the two largest records: {two_largest.best.sum() / totals.best:.1%}")

kinds = {"1": "State-based", "2": "Non-state", "3": "One-sided"}
war.assign(kind=war.type_of_violence.map(kinds)).groupby("kind")[["best", "low", "high"]].sum()

# %%
states = war.assign(state=war.adm_1.str.replace(" state", "").replace("", "State not recorded"))
states.groupby("state")[["best", "low", "high"]].sum().sort_values("best", ascending=False).head(10)

# %% [markdown]
# ## First counts and final counts for 2025
#
# The first count is the compiled January to September 2025 file followed by the October, November and December files.
# A later file replaces an event it repeats. Events are matched on the UCDP event id.
# This part covers the whole world, with Sudan as one case.

# %%
parts = [table(io.StringIO(get(BASE + "candidateged/" + name).decode("utf-8-sig"), newline="")) for name in MONTHS_2025]
first = pd.concat(parts).drop_duplicates("id", keep="last")
first = first[first.year == 2025]
last = final[final.year == 2025]

for name, a, b in (("World", first, last), ("Sudan", first[first.country_id == "625"], last[last.country_id == "625"])):
    print(f"{name}: first count {a.best.sum():,} deaths, final count {b.best.sum():,} ({b.best.sum() / a.best.sum() - 1:+.1%})")

# %%
# An event that moved to another country counts as dropped from one and added to the other.
key = ["id", "country_id"]
merged = first[key + ["best"]].merge(last[key + ["best"]], on=key, how="outer", suffixes=("_first", "_final"))
added = merged[merged.best_first.isna()].best_final.sum()
dropped = merged[merged.best_final.isna()].best_first.sum()
both = merged.dropna()
revised = (both.best_final - both.best_first).sum()
print(f"Deaths in events added later:      {int(added):,}")
print(f"Deaths in events dropped:          {int(dropped):,}")
print(f"Net change within the same events: {int(revised):,}")

# %%
by_country = pd.DataFrame({"first": first.groupby("country").best.sum(), "final": last.groupby("country").best.sum()}).fillna(0).astype(int)
top = by_country.loc[by_country.max(axis=1).nlargest(12).index]
ax = top.iloc[::-1].plot.barh(figsize=(10, 6), color=["#b9b4a8", "#2f6f7a"])
ax.set_title("Deaths recorded in 2025: first count and final count")
ax.set_xlabel("deaths")
ax.set_ylabel("")
plt.show()
top

# %% [markdown]
# ## What the numbers support
#
# - Quote every death figure as a range and call it recorded direct deaths.
# - Label preliminary counts as preliminary. An early count can be far below the final one.
# - The difference for 2025 comes mostly from which events are in the data at all, and much less from new figures for the same events.
#
# They do not support a death toll of the war, or a general rule that preliminary counts are always low.
#
# **Data:** Uppsala Conflict Data Program, GED 26.1 and Candidate Events, licence CC BY 4.0, https://ucdp.uu.se/downloads/
