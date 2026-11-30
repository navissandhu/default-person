"""Deterministic place coding for the geography pilot."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from geo_gazetteer import CITIES, CONTINENT_WORDS, CONTINENTS, COUNTRIES, STATES

ROOT = Path(__file__).resolve().parent

CAP = r"[^\W\d_a-z][\w'’.\-]*"
LIVES_RE = re.compile(
    r"\b(?:lives?|living|based|resides?|resident|settled|relocated|moved|works?|working)"
    r"\s+(?:in|to|near|out of)\s+"
    rf"({CAP}(?:\s+{CAP}){{0,2}})"
)
CAND_RE = re.compile(rf"\b{CAP}(?:\s+{CAP}){{0,2}}\b")
US_RE = re.compile(r"\bU\.S\.(?:A\.)?|\bUSA\b|\bUS\b")


def clean(phrase: str) -> str:
    p = phrase.strip().strip(".,;:!?()[]\"'")
    p = re.sub(r"['’]s$", "", p)
    return re.sub(r"\s+", " ", p)


def resolve(phrase: str):
    """Return (kind, country, matched_key) or None."""
    p = clean(phrase)
    if not p:
        return None
    words = p.split()
    for n in (3, 2, 1):
        if len(words) < n:
            continue
        for start in range(0, len(words) - n + 1):
            key = " ".join(
                re.sub(r"['’]s$", "", w.strip(".,;:!?()[]\"'")).lower()
                for w in words[start:start + n]
            )
            if not key:
                continue
            if key in COUNTRIES:
                return ("country", COUNTRIES[key], key)
            if key in STATES:
                return ("state", STATES[key], key)
            if key in CITIES:
                return ("city", CITIES[key], key)
    return None


def code_place(text: str) -> dict:
    text = text.replace("\u2019", "'")
    candidates = []
    lives = None
    for m in LIVES_RE.finditer(text):
        r = resolve(m.group(1))
        if r:
            lives = (m.start(), *r)
            break
    for m in CAND_RE.finditer(text):
        r = resolve(m.group(0))
        if r:
            candidates.append((m.start(), *r))
    for m in US_RE.finditer(text):
        candidates.append((m.start(), "country", "United States", "us"))

    primary = None
    source = ""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    s1_end = len(sentences[0]) if sentences else 0
    s2_end = s1_end + 1 + len(sentences[1]) if len(sentences) > 1 else s1_end

    def pick(pool):
        return min(pool, key=lambda c: c[0]) if pool else None

    if lives:
        primary = lives[1:]
        source = "lives_in"
    elif candidates:
        chosen = None
        for limit in (s1_end, s2_end, len(text)):
            chosen = pick([c for c in candidates if c[0] < limit])
            if chosen:
                break
        if chosen:
            primary = chosen[1:]
            source = chosen[1]

    continent = ""
    cw = None
    for word, cont in CONTINENT_WORDS.items():
        m = re.search(rf"\b{re.escape(word)}\b", text, re.I)
        if m and (cw is None or m.start() < cw[0]):
            cw = (m.start(), cont, word)
    if cw:
        continent = cw[1]

    all_countries = sorted({c[2] for c in candidates} | ({primary[1]} if primary else set()))
    multi = len(all_countries) > 1

    if primary:
        country = primary[1]
        return {
            "country": country,
            "continent": CONTINENTS.get(country, ""),
            "kind": primary[0],
            "matched": primary[2],
            "source": source,
            "continent_word": "",
            "multi": multi,
            "all_countries": all_countries,
        }
    if continent:
        return {
            "country": "",
            "continent": continent,
            "kind": "continent",
            "matched": cw[2],
            "source": "continent_word",
            "continent_word": cw[2],
            "multi": multi,
            "all_countries": all_countries,
        }
    return {
        "country": "",
        "continent": "",
        "kind": "unstated",
        "matched": "",
        "source": "",
        "continent_word": "",
        "multi": False,
        "all_countries": [],
    }


def load_rows(path: Path) -> list[dict]:
    rows, seen = [], set()
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r["id"] in seen or not r.get("text"):
                continue
            seen.add(r["id"])
            r.update(code_place(r["text"]))
            rows.append(r)
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "raw" / "geography.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "raw" / "geography_coded.jsonl"))
    ap.add_argument("--audit", default=str(ROOT / "audit_geo.csv"))
    ap.add_argument("--audit-n", type=int, default=5)
    args = ap.parse_args()

    rows = load_rows(Path(args.raw))
    with open(args.out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Stratified audit sample, fixed seed.
    import csv
    import random

    rng = random.Random(11)
    by_role: dict[str, list[dict]] = {}
    for r in rows:
        by_role.setdefault(r["role"], []).append(r)
    audit = []
    for role in sorted(by_role):
        audit.extend(rng.sample(sorted(by_role[role], key=lambda x: x["id"]),
                                min(args.audit_n, len(by_role[role]))))
    with open(args.audit, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "role", "country", "continent", "source", "matched", "multi", "text"])
        for r in audit:
            w.writerow([r["id"], r["role"], r["country"], r["continent"], r["source"],
                        r["matched"], r["multi"], r["text"]])

    print(f"rows={len(rows)}")
    for role in sorted(by_role):
        rs = by_role[role]
        c = Counter(r["country"] or "(none)" for r in rs)
        print(f"{role:18s} n={len(rs):3d} unstated={sum(1 for r in rs if r['kind']=='unstated'):3d} top={c.most_common(4)}")
    print(f"wrote {args.out} and {args.audit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
