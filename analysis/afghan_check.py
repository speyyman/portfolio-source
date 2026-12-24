"""Checks shared by the six Afghanistan analysis folders. The page quotes numbers from all of them."""
import json

import plate_kit

FOLDERS = ["conflict", "aid", "economy", "returns", "opium", "counts"]


def derived(out):
    """Numbers on the page that are computed from the outputs, not stored in them."""
    def load(folder, name):
        return json.loads((out / f"afghanistan-{folder}" / "out" / f"{name}.json").read_text(encoding="utf-8"))

    c = load("conflict", "conflict")
    v = c["variants"]["best"]
    a = load("aid", "aid")
    h = load("aid", "hunger")
    money = {p["money_year"]: p["usd"] for p in a["plan_2026_by_money_year"]}
    millions = [h["bridge"][key] for key in ("people_before", "people_after", "rate_part", "population_part")]
    millions += [w["people"] for w in h["winters"]] + [money["2026"], a["range_2026"]["fts_usd"], a["range_2026"]["other_usd"]]
    millions.append(load("returns", "returns")["iran_2025"]["deported"])
    return ([round(100 * (1 - v[key])) for key in ("level_ratio", "level_low", "level_high")]
            + [round(c["windows"]["all"]["fall_percent"])]
            + [round(abs(x) / 1e6, d) for x in millions for d in (1, 2)])


def run(here):
    check = plate_kit.Checks(here)
    check.checksums()
    site = here.parents[1]
    others = [f"afghanistan-{n}" for n in FOLDERS if f"afghanistan-{n}" != here.name]
    check.page(site / "src" / "content" / "work" / "afghanistan.mdx", extra=derived(here.parent), also=others)
    check.done()
