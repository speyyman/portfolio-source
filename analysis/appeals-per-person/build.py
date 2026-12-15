"""Money asked and reported per person, for every 2025 country appeal with a caseload. Run: python -I build.py"""
import json
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
sys.path.insert(0, str(HERE.parent))
import plate_kit as k  # noqa: E402

MARK = {"Sudan": k.IMAGE, "Afghanistan": k.METHOD}


def load(name):
    return json.loads((RAW / name).read_text(encoding="utf-8"))["data"]


def caseload(plan_id):
    """(people in need, people targeted) from the plan-level caseload."""
    best = {}
    for a in load(f"caseload-{plan_id}.json").get("attachments") or []:
        if a.get("type") != "caseLoad":
            continue
        values = a["attachmentVersion"]["value"]["metrics"]["values"]["totals"]
        got = {v["type"]: int(float(v["value"])) for v in values if v["value"] not in (None, "")}  # some arrive as text
        if got.get("inNeed", 0) > best.get("inNeed", 0):
            best = got
    return best.get("inNeed"), best.get("target")


# Names that would be cut off beside a bar.
LABELS = {"Central African Republic": "Central African R.", "Democratic Republic of the Congo": "DR Congo",
          "Syrian Arab Republic": "Syria", "Palestinian territory": "Palestinian terr.", "Myanmar (Original)": "Myanmar",
          "Myanmar (Earthquake)": "Myanmar, quake", "Mozambique (Drought)": "Mozamb., drought",
          "Mozambique (Cyclones)": "Mozamb., cyclones", "Viet Nam (Typhoon Yagi": "Viet Nam, Yagi",
          "Viet Nam (Multiple Typhoons": "Viet Nam, storms"}


def rows():
    out, left_out = [], []
    for p in load("plans.json"):
        name = p["planVersion"]["name"]
        types = [c["name"] for c in p["categories"] if c.get("group") == "planType"]
        if any("Regional" in t for t in types):
            left_out.append({"id": p["id"], "name": name, "why": "regional plan, overlaps country plans"})
            continue
        need, target = caseload(p["id"])
        money = load(f"funding-{p['id']}.json")
        asked = money["requirements"]["totalRevisedReqs"]
        funded = money["report1"]["fundingTotals"]["total"]
        if not (need and target and asked):
            left_out.append({"id": p["id"], "name": name, "why": "no people in need, people targeted or requirement"})
            continue
        short = re.sub(r"\s*\b20\d\d\b.*$", "", p["planVersion"]["shortName"]).strip() or name
        short = short.replace("occupied Palestinian territory", "Palestinian territory").replace("Occupied Palestinian Territory", "Palestinian territory")
        short = re.sub(r"\s*\((?:HNRP|HRP|FA)\)", "", short)
        out.append({"id": p["id"], "name": name, "short": LABELS.get(short, short), "type": ", ".join(types),
                    "in_need": need, "targeted": target, "asked": asked, "funded": funded,
                    "funded_percent": round(100 * funded / asked), "funded_per_need": round(funded / need, 1),
                    "asked_per_target": round(asked / target, 1), "funded_per_target": round(funded / target, 1)})
    return sorted(out, key=lambda r: r["funded_per_need"]), left_out


def summary(data, left_out):
    values = [r["funded_per_need"] for r in data]
    return {"plans": len(data), "left_out": len(left_out), "listed": len(data) + len(left_out),
            "median_funded_per_need": round(statistics.median(values), 1), "lowest": data[:6], "highest": data[-3:],
            "median_funded_percent": round(statistics.median(r["funded_percent"] for r in data)),
            "under_ten_dollars": sum(v < 10 for v in values),
            "asked_total_billion": round(sum(r["asked"] for r in data) / 1e9, 1),
            "funded_total_billion": round(sum(r["funded"] for r in data) / 1e9, 1),
            "sudan": next(r for r in data if r["short"] == "Sudan"),
            "afghanistan": next(r for r in data if r["short"] == "Afghanistan")}


def colour(r):
    return MARK.get(r["short"], k.RECORD)


def plate_ranked(data):
    w, left, right, row = 320, 134, 262, 19
    top = max(r["funded_per_need"] for r in data)
    cap = 200
    body = [k.text(0, 14, "US$ reported per person in need")]
    for i, r in enumerate(data):
        y = 26 + i * row
        v = r["funded_per_need"]
        width = min(v, cap) / cap * (right - left)
        body += [k.text(0, y + 11, r["short"], k.TEXT if r["short"] in MARK else k.TEXT2, size=12),
                 k.rect(left, y + 2, max(width, 1), 11, colour(r)),
                 k.text(w, y + 11, f"${v:,.0f}" + ("+" if v > cap else ""), k.TEXT, "end", 12)]
    k.svg(HERE, "ranked.svg", w, 30 + len(data) * row, "Money reported per person in need, 2025 appeals",
          " ".join(f"{r['short']}: {r['funded_per_need']}." for r in data) + f" The largest is {top}, drawn cut off at {cap}.", body)


def plate_pairs(data, narrow):
    """Asked and reported per person targeted, one line per plan."""
    w = 320 if narrow else 600
    cap = 500
    left, right, row = 134, w - 12, 19
    sx = lambda v: left + min(v, cap) / cap * (right - left)
    body = [k.dot(5, 9, 4, k.NEUTRAL), k.text(14, 14, "asked"), k.dot(78, 9, 4, k.RECORD), k.text(87, 14, "reported")]
    order = sorted(data, key=lambda r: r["asked_per_target"])
    for v in range(0, cap + 1, 100):
        body += [k.line(sx(v), 24, sx(v), 30 + len(order) * row, k.RULE), k.text(sx(v), 44 + len(order) * row, f"${v}", anchor="middle", size=11)]
    for i, r in enumerate(order):
        y = 34 + i * row
        body += [k.text(0, y + 4, r["short"], k.TEXT if r["short"] in MARK else k.TEXT2, size=12),
                 k.line(sx(r["funded_per_target"]), y, sx(r["asked_per_target"]), y, k.RULE_STRONG, 2),
                 k.dot(sx(r["asked_per_target"]), y, 4, k.NEUTRAL), k.dot(sx(r["funded_per_target"]), y, 4, colour(r))]
    k.svg(HERE, "pairs-narrow.svg" if narrow else "pairs.svg", w, 52 + len(order) * row, "Asked and reported per person targeted",
          " ".join(f"{r['short']}: asked {r['asked_per_target']}, reported {r['funded_per_target']}." for r in order)
          + f" Values above {cap} are drawn at {cap}.", body)


def main():
    data, left_out = rows()
    k.write_json(HERE, "plans.json", data)
    k.write_json(HERE, "left_out.json", left_out)
    k.write_json(HERE, "summary.json", summary(data, left_out))
    plate_ranked(data)
    plate_pairs(data, False)
    plate_pairs(data, True)


if __name__ == "__main__":
    main()
