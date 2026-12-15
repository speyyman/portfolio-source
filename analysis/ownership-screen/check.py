"""Data checks for the screen of Ericsson's subsidiaries. Its numbers are quoted on the Ericsson page, whose check reads out/.
Exit code 0 when all pass. Run after fetch.py and build.py."""
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW, OUT = HERE / "raw", HERE / "out"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))  # python -I leaves the script folder off the path
import screen  # noqa: E402
import build  # noqa: E402
csv.field_size_limit(10_000_000)

failures = []


def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def main():
    for p in load("provenance.json"):
        check(hashlib.sha256((RAW / p["file"]).read_bytes()).hexdigest() == p["sha256"], f"checksum {p['file']}")

    # The matcher, on names written by hand.
    check(screen.normalise("Acme S.A.") == screen.normalise("ACME SA") == "acme", "legal forms are ignored")
    check(screen.normalise("PJSC Acme") == screen.normalise("Public Joint Stock Company Acme") == "acme", "Russian legal forms are ignored")
    check(screen.normalise("Försäkring & Co") == "forsakring and", "accents and & are folded")
    toy = screen.index({"T": {"1": ["Northern Star Shipping Trading LLC"]}})
    check(screen.screen("NORTHERN STAR SHIPPING TRADING", toy)[0] != [], "an exact name is found")
    check(screen.screen("Northern Star Shipping Trading Group", toy)[1] != [], "a near name is held for review")
    check(screen.screen("Southern Moon Holdings", toy) == ([], []), "an unrelated name is not matched")

    # Planted match: a real listed name from each list, restyled, must come back.
    lists = {"OFAC SDN": screen.ofac(RAW / "SDN.CSV", RAW / "ALT.CSV"),
             "UK": {k: v["names"] for k, v in screen.uk(RAW / "uk.xml").items()},
             "UN": screen.un(RAW / "un.xml"),
             "EU": build.eu_entities()}
    idx = screen.index(lists)
    for lst in lists:
        key, name = next((key, listed) for l, key, listed, n in idx if l == lst and len(n.split()) >= 3)
        exact, _ = screen.screen(f"  {name.lower()} Ltd. ", idx)
        check(any(x["list"] == lst and x["id"] == key for x in exact), f"planted name from {lst} is found")

    s, tree = load("summary.json"), load("tree.json")
    check(s["names_total"] == len(idx), "name total recomputes")
    check(all(s["lists"][k]["entities"] == len(v) for k, v in lists.items()), "entity counts recompute")
    check(len(tree) == s["companies_screened"] == s["subsidiaries"] + 1, "every company was screened once")
    check(len({c["lei"] for c in tree}) == len(tree), "no company twice")
    check(s["with_exact"] == sum(bool(c["exact"]) for c in tree), "exact count matches the rows")

    listed = {(l, key, name) for l, key, name, _ in idx}
    shown = [(x["list"], x["id"], x["listed_name"]) for c in tree for x in c["exact"] + c["review"]]
    shown += [(x["list"], x["id"], x["listed_name"]) for x in s["sweep_hits"]]
    check(all(x in listed for x in shown), "every listed name shown comes from an organisation entry")

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
