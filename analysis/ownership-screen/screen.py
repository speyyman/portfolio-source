"""Name matching and list reading. Only entries for organisations are read; individuals, vessels and
aircraft are skipped before any name is taken."""
import csv
import re
import unicodedata
import xml.etree.ElementTree as ET

# Words that only say what kind of company it is. Removed before names are compared.
LEGAL_FORMS = {
    "ab", "aktiebolag", "ag", "aktsiaselts", "as", "a s", "bv", "co", "company", "corp", "corporation", "eood",
    "gmbh", "inc", "incorporated", "jsc", "kk", "kft", "limited", "liability", "llc", "ltd", "nv", "ooo", "oao",
    "zao", "pao", "ao", "pjsc", "cjsc", "ojsc", "oy", "plc", "private", "pte", "pty", "sa", "sl", "spa", "sro", "srl", "uab", "zoo",
}
JOINT_STOCK = re.compile(r"\b(?:(?:public|open|closed)\s+)?joint[\s-]+stock\b")
DOTTED = re.compile(r"\b(?:\w\.){2,}(?:\w\b)?")


def normalise(name):
    s = DOTTED.sub(lambda m: m.group(0).replace(".", ""), name)  # "S.A." -> "SA"
    s = unicodedata.normalize("NFKD", s.casefold())
    s = "".join(c for c in s if not unicodedata.combining(c)).replace("&", " and ")
    words = re.sub(r"[^\w]+", " ", JOINT_STOCK.sub(" ", s)).split()
    return " ".join(w for w in words if w not in LEGAL_FORMS)


def jaccard(a, b):
    a, b = set(a.split()), set(b.split())
    return len(a & b) / len(a | b) if a and b else 0.0


def ofac(sdn_path, alt_path):
    """{entry id: [names]} for SDN entries that are neither a person, a vessel nor an aircraft."""
    with open(sdn_path, encoding="latin-1", newline="") as f:
        out = {r[0]: [r[1]] for r in csv.reader(f) if len(r) > 2 and r[2].strip() == "-0-"}
    with open(alt_path, encoding="latin-1", newline="") as f:
        for r in csv.reader(f):
            if len(r) > 3 and r[0] in out:
                out[r[0]].append(r[3])
    return out


def uk(path):
    """{unique id: {names, un}} for entity designations on the UK Sanctions List."""
    out = {}
    for d in ET.parse(path).getroot().iter("Designation"):
        if d.findtext("IndividualEntityShip") != "Entity":
            continue
        names = []
        for n in d.findall("./Names/Name"):
            parts = [(n.findtext(f"Name{i}") or "").strip() for i in range(1, 7)]
            names.append(" ".join(p for p in parts if p))
        out[d.findtext("UniqueID")] = {"names": [n for n in names if n], "un": (d.findtext("UNReferenceNumber") or "").strip()}
    return out


def un(path):
    """{reference number: [names]} for entities on the UN Security Council consolidated list."""
    out = {}
    for e in ET.parse(path).getroot().iter("ENTITY"):
        parts = [(e.findtext(t) or "").strip() for t in ("FIRST_NAME", "SECOND_NAME", "THIRD_NAME")]
        names = [" ".join(p for p in parts if p)]
        names += [(a.findtext("ALIAS_NAME") or "").strip() for a in e.findall("ENTITY_ALIAS")]
        out[(e.findtext("REFERENCE_NUMBER") or "").strip().rstrip(".")] = [n for n in names if n]
    return out


def index(lists):
    """[(list, entry id, listed name, normalised name)] over {list: {id: [names]}}."""
    return [(lst, key, name, normalise(name))
            for lst, entries in lists.items() for key, names in entries.items() for name in names if normalise(name)]


def screen(name, idx, review_at=0.8):
    """(exact matches, candidates for a person to review) for one name."""
    q = normalise(name)
    exact, review = [], []
    for lst, key, listed, n in idx:
        if q == n:
            exact.append({"list": lst, "id": key, "listed_name": listed})
        elif len(q.split()) > 1 and jaccard(q, n) >= review_at:
            review.append({"list": lst, "id": key, "listed_name": listed})
    return exact, review
