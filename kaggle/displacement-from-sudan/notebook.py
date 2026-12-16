# %% [markdown]
# # Displacement from Sudan, 2015 to 2025
#
# How many people from Sudan were displaced at the end of each year, and where did refugees and asylum-seekers live at the end of 2025?
#
# The figures are year-end stocks from the UNHCR Refugee Population Statistics Database. They count people in a situation on a date.
# They are not counts of new movements. The notebook asks the UNHCR API when it runs.

# %%
import json
import urllib.request

import matplotlib.pyplot as plt
import pandas as pd

API = "https://api.unhcr.org/population/v1/population/"
END_YEAR = 2025
PARTS = {"idps": "Internally displaced", "refugees": "Refugees", "asylum_seekers": "Asylum-seekers"}


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "research-notebook/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read())


def number(value):
    return 0 if value in ("-", None, "") else int(value)


# %% [markdown]
# ## People displaced at the end of each year

# %%
items = get(f"{API}?limit=100&yearFrom=2015&yearTo={END_YEAR}&coo=SDN&cf_type=ISO")["items"]
yearly = pd.DataFrame([{"year": i["year"], **{label: number(i[key]) for key, label in PARTS.items()}} for i in items])
yearly = yearly.set_index("year").sort_index()

ax = yearly.plot.bar(stacked=True, figsize=(10, 4.5), color=["#2f6f7a", "#94b3a2", "#bd8d91"])
ax.set_title("People from Sudan displaced, end of each year")
ax.set_xlabel("")
ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1e6:.0f}m")
plt.show()

yearly.assign(Total=yearly.sum(axis=1), Change=yearly.sum(axis=1).diff())

# %% [markdown]
# ## Where refugees and asylum-seekers lived at the end of 2025

# %%
rows, page, pages = [], 1, 1
while page <= pages:
    reply = get(f"{API}?limit=1000&page={page}&year={END_YEAR}&coo=SDN&coa_all=true&cf_type=ISO")
    pages = reply["maxPages"]
    rows += [{"country": i["coa_name"], "people": number(i["refugees"]) + number(i["asylum_seekers"])} for i in reply["items"]]
    page += 1
hosts = pd.DataFrame(rows)
hosts = hosts[hosts.people > 0].sort_values("people", ascending=False).set_index("country")
total = hosts.people.sum()

ax = hosts.head(8).iloc[::-1].plot.barh(figsize=(10, 4.5), color="#2f6f7a", legend=False)
ax.set_title("Host countries, end of 2025")
ax.set_ylabel("")
plt.show()

print(f"Refugees and asylum-seekers from Sudan: {total:,} in {len(hosts)} countries")
print(f"Share in the three largest hosts: {hosts.people.head(3).sum() / total:.1%}")
hosts.head(8)

# %% [markdown]
# ## Reading these numbers
#
# - Quote internal and cross-border displacement separately, as year-end stocks.
# - A fall from one year end to the next is not on its own a sign of recovery.
# - UNHCR says its internal displacement figures are not a complete picture and points to the Internal Displacement Monitoring Centre.
# - Return figures are not subtracted here.
#
# **Data:** UNHCR Refugee Population Statistics Database, licence CC BY 4.0, https://www.unhcr.org/refugee-statistics/
