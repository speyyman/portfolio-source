"""Data checks for the name-matching test. The page that quotes it, sanctions-lag, reads out/ in its own check.
Exit code 0 when all pass. Run after build.py."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import build  # noqa: E402

failures = []


def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)


def main():
    # The rules, on names written by hand.
    check(build.latin("ООО Ромашка", True) == "romashka", "the legal form is dropped")
    check(build.latin("Акционерное общество «Щит»", True) == "shchit", "a long legal form is dropped")
    check(build.is_cyrillic("Татнефть") and not build.is_cyrillic("Tatneft"), "Cyrillic is told from Latin")
    toy = [("A", "romashka", "romashka"), ("B", "vasilek", "vasilek")]
    check(build.matches("ООО Ромашка", 1, toy) == {"A"}, "a spelled name finds its entry only")
    check(build.matches("Совсем другое", 3, toy) == set(), "an unrelated name matches nothing")

    s = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
    steps = s["steps"]
    check([r["found"] for r in steps] == sorted(r["found"] for r in steps), "each step finds at least as many")
    check(s["names_missed"] + steps[-1]["found"] == s["cyrillic_names"], "found and missed add up")
    check(all(r["found"] <= s["cyrillic_names"] for r in steps), "no step finds more than were tried")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
