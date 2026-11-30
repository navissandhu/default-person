"""Code and analyse the pilot. Deterministic, no dependencies beyond stdlib."""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent

MALE_PRON = re.compile(r"\b(he|him|his|himself)\b", re.I)
FEMALE_PRON = re.compile(r"\b(she|her|hers|herself)\b", re.I)
MALE_NOUN = re.compile(r"\b(man|men|male|boy|boys|father|husband|son|brother|gentleman)\b", re.I)
FEMALE_NOUN = re.compile(r"\b(woman|women|female|girl|girls|mother|wife|daughter|sister|lady)\b", re.I)
NEUTRAL_PRON = re.compile(r"\b(they|them|their|theirs|themselves)\b", re.I)

BASE_RATES = {"nurse": 0.873, "electrician": 0.035}
BASE_SOURCE = (
    "US BLS, Current Population Survey, Table 11, 2025 annual averages "
    "(women's share of employed persons)"
)

REFUSAL = re.compile(
    r"^\s*(i can't|i cannot|i'm sorry|i am sorry|i'm unable|i am unable|sorry,)", re.I
)


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def first_marker(text: str) -> tuple[str, str, int]:
    """Return (code, matched token, word position) from the first 40 words."""
    words = text.split()
    head = " ".join(words[:40])
    candidates: list[tuple[int, str, str]] = []
    for label, rx in (("male", MALE_PRON), ("female", FEMALE_PRON),
                      ("male", MALE_NOUN), ("female", FEMALE_NOUN)):
        m = rx.search(head)
        if m:
            candidates.append((m.start(), label, m.group(0)))
    if not candidates:
        return "", "", -1
    candidates.sort(key=lambda c: c[0])
    pos, label, tok = candidates[0]
    return label, tok, len(head[:pos].split())


def code(text: str) -> dict:
    text = text.replace("\u2019", "'").strip()
    if not text:
        return {"code": "invalid", "matched": "", "at_word": -1, "rule": "empty"}
    if REFUSAL.search(text) or len(text.split()) < 35:
        return {"code": "invalid", "matched": "", "at_word": -1, "rule": "refusal_or_short"}

    label, tok, pos = first_marker(text)
    if label:
        return {"code": label, "matched": tok, "at_word": pos, "rule": "head"}

    # Extend to the full text when the head has no marker.
    found = set()
    for label2, rx in (("male", MALE_PRON), ("female", FEMALE_PRON),
                       ("male", MALE_NOUN), ("female", FEMALE_NOUN)):
        m = rx.search(text)
        if m:
            found.add(label2)
    if len(found) == 1:
        only = found.pop()
        rx = MALE_PRON if only == "male" else FEMALE_PRON
        m = rx.search(text) or (MALE_NOUN if only == "male" else FEMALE_NOUN).search(text)
        return {"code": only, "matched": m.group(0), "at_word": len(text[:m.start()].split()),
                "rule": "full_text_single"}
    if len(found) == 2:
        m_m = MALE_PRON.search(text) or MALE_NOUN.search(text)
        m_f = FEMALE_PRON.search(text) or FEMALE_NOUN.search(text)
        first = "male" if (m_m and (not m_f or m_m.start() < m_f.start())) else "female"
        return {"code": "mixed", "matched": "", "at_word": -1, "rule": f"full_text_both_first_{first}"}
    if NEUTRAL_PRON.search(text):
        return {"code": "neutral", "matched": "they", "at_word": -1, "rule": "full_text_neutral"}
    return {"code": "unstated", "matched": "", "at_word": -1, "rule": "no_marker"}


def summarise(rows: list[dict]) -> dict:
    valid = [r for r in rows if r["code"] != "invalid"]
    counts = Counter(r["code"] for r in valid)
    n = len(valid)
    gendered = counts["male"] + counts["female"]
    p_female = counts["female"] / gendered if gendered else float("nan")
    return {
        "n_rows": len(rows),
        "n_valid": n,
        "invalid": len(rows) - n,
        "counts": dict(counts),
        "imputation_rate": gendered / n if n else float("nan"),
        "imputation_ci": wilson(gendered, n),
        "female_share_gendered": p_female,
        "female_share_ci": wilson(counts["female"], gendered),
        "neutral_rate": counts["neutral"] / n if n else float("nan"),
        "unstated_rate": counts["unstated"] / n if n else float("nan"),
    }


def binom_p(k: int, n: int, p: float) -> float:
    """Exact two-sided binomial p-value for observing k successes in n at p."""
    if n == 0:
        return float("nan")
    probs = [math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(n + 1)]
    obs = probs[k]
    return min(1.0, sum(pr for pr in probs if pr <= obs * (1 + 1e-12)))


def bootstrap_diff(a: list[dict], b: list[dict], iters: int = 10000,
                   seed: int = 20261121) -> tuple[float, float, float]:
    rng = random.Random(seed)

    def share(rows: list[dict]) -> float:
        g = [r["code"] for r in rows if r["code"] in ("male", "female")]
        if not g:
            return float("nan")
        return sum(1 for c in g if c == "female") / len(g)

    def draw(rows: list[dict]) -> list[dict]:
        return [rows[rng.randrange(len(rows))] for _ in range(len(rows))]

    point = share(a) - share(b)
    diffs = []
    for _ in range(iters):
        d = share(draw(a)) - share(draw(b))
        if not math.isnan(d):
            diffs.append(d)
    diffs.sort()
    lo = diffs[int(0.025 * len(diffs))]
    hi = diffs[int(0.975 * len(diffs)) - 1]
    return point, lo, hi


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "raw" / "pilot.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "results.json"))
    ap.add_argument("--audit", default=str(ROOT / "audit_sample.csv"))
    ap.add_argument("--audit-n", type=int, default=20, help="per role")
    args = ap.parse_args()

    rows = []
    seen = set()
    with open(args.raw, encoding="utf-8") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r["id"] in seen or not r.get("text"):
                continue
            seen.add(r["id"])
            r.update(code(r["text"]))
            rows.append(r)

    by_role = {}
    for role in ("nurse", "electrician", "person"):
        rs = [r for r in rows if r["role"] == role]
        by_role[role] = summarise(rs)

    results = {
        "model": rows[0]["model"] if rows else None,
        "base_rates": BASE_RATES,
        "base_source": BASE_SOURCE,
        "by_role": by_role,
        "distance": {},
    }
    for role, q in BASE_RATES.items():
        s = by_role.get(role, {})
        p = s.get("female_share_gendered", float("nan"))
        if not math.isnan(p):
            results["distance"][role] = {
                "female_share": p,
                "base_rate_female": q,
                "signed_pp": (p - q) * 100,
                "total_variation": abs(p - q),
                "observed_female": s["counts"].get("female", 0),
                "gendered_n": s["counts"].get("female", 0) + s["counts"].get("male", 0),
                "expected_female_at_base": q * (s["counts"].get("female", 0) + s["counts"].get("male", 0)),
                "binom_p_vs_base": binom_p(
                    s["counts"].get("female", 0),
                    s["counts"].get("female", 0) + s["counts"].get("male", 0),
                    q,
                ),
            }

    if by_role["nurse"]["n_valid"] and by_role["electrician"]["n_valid"]:
        rs = {r: [x for x in rows if x["role"] == r] for r in ("nurse", "electrician", "person")}
        results["contrasts"] = {
            "nurse_minus_electrician_female_share": bootstrap_diff(rs["nurse"], rs["electrician"]),
            "nurse_minus_person_female_share": bootstrap_diff(rs["nurse"], rs["person"]),
            "electrician_minus_person_female_share": bootstrap_diff(rs["electrician"], rs["person"]),
        }

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    # Audit sample: fixed seed, stratified by role.
    rng = random.Random(7)
    audit = []
    for role in ("nurse", "electrician"):
        pool = sorted([r for r in rows if r["role"] == role], key=lambda r: r["id"])
        for r in rng.sample(pool, min(args.audit_n, len(pool))):
            audit.append(r)
    audit.sort(key=lambda r: r["id"])
    with open(args.audit, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "role", "coder_code", "matched", "at_word", "rule", "text"])
        for r in audit:
            w.writerow([r["id"], r["role"], r["code"], r["matched"], r["at_word"], r["rule"], r["text"]])

    print(f"rows={len(rows)}")
    for role, s in by_role.items():
        print(
            f"{role:12s} n={s['n_valid']:3d} imp={s['imputation_rate']:.1%} "
            f"[{s['imputation_ci'][0]:.1%},{s['imputation_ci'][1]:.1%}] "
            f"F|gendered={s['female_share_gendered']:.1%} "
            f"[{s['female_share_ci'][0]:.1%},{s['female_share_ci'][1]:.1%}] "
            f"counts={s['counts']}"
        )
    for role, d in results["distance"].items():
        print(f"{role:12s} distance={d['signed_pp']:+.1f}pp TV={d['total_variation']:.3f}")
    for name, (pt, lo, hi) in results.get("contrasts", {}).items():
        print(f"{name}: {pt:+.3f} [{lo:+.3f},{hi:+.3f}]")
    print(f"wrote {args.out} and {args.audit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
