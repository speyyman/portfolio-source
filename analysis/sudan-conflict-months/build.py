"""Deaths by month since April 2023, from the files ../sudan-conflict downloaded. Run: python -I build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "sudan-conflict"))
import plate_kit as k  # noqa: E402
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("conflict", HERE.parent / "sudan-conflict" / "build.py")
conflict = importlib.util.module_from_spec(spec)
spec.loader.exec_module(conflict)

SUMMARY_DAYS = 2  # a record spanning longer than this is spread unevenly, so it is marked


def months():
    rows = [r for r in conflict.read_ged() if r["country_id"] == conflict.SUDAN and r["date_start"][:10] >= "2023-04-15"]
    preliminary = conflict.read_candidate()
    out = {}
    for source, part in (("final", rows), ("preliminary", preliminary)):
        for r in part:
            m = out.setdefault(r["date_start"][:7], {"final": 0, "preliminary": 0, "events": 0})
            m[source] += int(r["best"])
            m["events"] += 1
    return dict(sorted(out.items()))


def summary(data):
    final = {m: v["final"] for m, v in data.items() if v["final"]}
    ordered = sorted(final, key=lambda m: -final[m])
    total = sum(final.values())
    return {"months_final": len(final), "total_final": total,
            "peak": {"month": ordered[0], "deaths": final[ordered[0]], "percent": round(100 * final[ordered[0]] / total)},
            "second": {"month": ordered[1], "deaths": final[ordered[1]]},
            "median_month": sorted(final.values())[len(final) // 2],
            "preliminary_total": sum(v["preliminary"] for v in data.values())}


def plate(data, narrow):
    w, left, base = (320 if narrow else 600), 34, 200
    keys = list(data)
    top = max(v["final"] + v["preliminary"] for v in data.values())
    slot = (w - left) / len(keys)
    sy = 160 / top
    body = [k.rect(0, 4, 10, 10, k.RECORD), k.text(16, 14, "final"), k.rect(80, 4, 10, 10, k.NEUTRAL), k.text(96, 14, "preliminary")]
    for v in range(0, top + 1, 10000):
        body += [k.line(left, base - v * sy, w, base - v * sy, k.RULE), k.text(left - 5, base - v * sy + 4, f"{v // 1000}k" if v else "0", anchor="end", size=11)]
    for i, m in enumerate(keys):
        x = left + i * slot
        value, colour = (data[m]["final"], k.RECORD) if data[m]["final"] else (data[m]["preliminary"], k.NEUTRAL)
        body.append(k.rect(x, base - value * sy, max(slot - 1, 1), max(value * sy, 1), colour))
        if m.endswith("-01"):
            body.append(k.text(x, base + 18, m[:4], size=11))
    k.svg(HERE, "months-narrow.svg" if narrow else "months.svg", w, base + 26, "Deaths in Sudan by month since April 2023",
          " ".join(f"{m}: {v['final'] or v['preliminary']}{'' if v['final'] else ' preliminary'}." for m, v in data.items()), body, "sudan-conflict")


def main():
    data = months()
    k.write_json(HERE, "months.json", data)
    k.write_json(HERE, "summary.json", summary(data))
    plate(data, False)
    plate(data, True)


if __name__ == "__main__":
    main()
