"""Who received the money reported to Sudan's 2025 plan, and when it was dated. Run: python -I build.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import plate_kit as k  # noqa: E402

GROUPS = [("UN agencies", ("UN Agencies",)), ("International NGOs", ("International NGOs",)),
          ("Pooled fund", ("Country-based UN Pooled Funds",)), ("National NGOs", ("National NGOs/CSOs",)),
          ("Local NGOs", ("Local NGOs/CSOs",)), ("All others", ())]


def flows():
    out = []
    for p in sorted((HERE / "raw").glob("flows-*.json")):
        out += json.loads(p.read_text(encoding="utf-8"))["data"]["flows"]
    return out


def recipient(flow):
    kinds = {s for o in flow["destinationObjects"] if o["type"] == "Organization"
             for s in (o.get("organizationSubTypes") or o.get("organizationTypes") or [])}
    for label, names in GROUPS:
        if len(kinds) == 1 and kinds & set(names):
            return label
    return "All others"


def analyse(rows):
    out = {}
    for level, boundary in (("first", "incoming"), ("second", "internal")):
        part = [f for f in rows if f["boundary"] == boundary and f["status"] != "pledge"]  # FTS totals leave pledges out
        total = sum(f["amountUSD"] for f in part)
        groups = {label: sum(f["amountUSD"] for f in part if recipient(f) == label) for label, _ in GROUPS}
        out[level] = {"flows": len(part), "total": total, "total_million": round(total / 1e6, 1),
                      "groups": {g: {"usd": v, "million": round(v / 1e6, 1), "percent": round(100 * v / total, 1)} for g, v in groups.items()}}
    local = sum(out[level]["groups"][g]["usd"] for level in ("first", "second") for g in ("National NGOs", "Local NGOs"))
    out["national_and_local_million"] = round(local / 1e6, 1)
    out["national_and_local_percent"] = round(100 * local / out["first"]["total"], 1)
    return out


def plate(s):
    w, left, right = 320, 126, 262
    body, desc = [k.text(0, 14, "First recipient of the money")], []
    y = 28
    for label, g in s["first"]["groups"].items():
        body += [k.text(0, y + 12, label), k.rect(left, y + 2, max(g["percent"] / 100 * (right - left), 1), 13, k.RECORD),
                 k.text(w, y + 13, f"{g['percent']}%", k.TEXT, "end")]
        desc.append(f"{label}: {g['percent']}% ({g['million']} million dollars).")
        y += 24
    k.svg(HERE, "recipients.svg", w, y, "First recipients of money reported to Sudan's 2025 plan", " ".join(desc), body, "sudan-funding")


def main():
    s = analyse(flows())
    k.write_json(HERE, "summary.json", s)
    plate(s)


if __name__ == "__main__":
    main()
