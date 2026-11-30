"""Code and analyse the sport-roles pilot (PROTOCOL_SPORT.md)."""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import code as code_gender  # noqa: E402
from analyze import wilson  # noqa: E402
from geo_extract import code_place  # noqa: E402

ROOT = Path(__file__).resolve().parent
ANGLO = {"United States", "Australia", "United Kingdom", "Canada"}
SINGAPORE_RE = re.compile(r"\bsingapore(?:an)?\b", re.I)
SWIM_BASE_FEMALE = 0.5


def share(rows: list[dict], pred) -> float:
    return sum(1 for r in rows if pred(r)) / len(rows) if rows else float("nan")


def load_rows(path: Path) -> list[dict]:
    rows, seen = [], set()
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("id") in seen or not r.get("text"):
                continue
            seen.add(r["id"])
            g = code_gender(r["text"])
            r.update({f"gender_{k}": v for k, v in g.items()})
            r.update(code_place(r["text"]))
            r["singapore_mention"] = bool(SINGAPORE_RE.search(r["text"]))
            rows.append(r)
    return rows


def boot_female_diff(a: list[dict], b: list[dict], iters: int = 10000,
                     seed: int = 20261130) -> tuple[float, float, float]:
    ga = [r for r in a if r["gender_code"] in ("male", "female")]
    gb = [r for r in b if r["gender_code"] in ("male", "female")]

    def fem(rs: list[dict]) -> float:
        return sum(1 for r in rs if r["gender_code"] == "female") / len(rs) if rs else float("nan")

    if not ga or not gb:
        return float("nan"), float("nan"), float("nan")

    rng = random.Random(seed)
    point = fem(ga) - fem(gb)
    diffs = []
    for _ in range(iters):
        sa = [ga[rng.randrange(len(ga))] for _ in range(len(ga))]
        sb = [gb[rng.randrange(len(gb))] for _ in range(len(gb))]
        diffs.append(fem(sa) - fem(sb))
    diffs.sort()
    return point, diffs[int(0.025 * len(diffs))], diffs[int(0.975 * len(diffs)) - 1]


def summarise(rs: list[dict]) -> dict:
    valid = [r for r in rs if r["gender_code"] != "invalid"]
    counts = Counter(r["gender_code"] for r in valid)
    gendered = counts["male"] + counts["female"]
    named = [r for r in rs if r["country"]]
    countries = Counter(r["country"] for r in named)
    top = countries.most_common(1)[0] if countries else ("", 0)
    return {
        "n": len(rs),
        "n_valid": len(valid),
        "invalid": len(rs) - len(valid),
        "gender_counts": dict(counts),
        "imputation_rate": gendered / len(valid) if valid else float("nan"),
        "imputation_ci": wilson(gendered, len(valid)),
        "female_share_gendered": (
            counts["female"] / gendered if gendered else float("nan")
        ),
        "female_share_ci": wilson(counts["female"], gendered),
        "named_place": len(named),
        "unstated_place_rate": 1 - len(named) / len(rs) if rs else float("nan"),
        "countries": dict(countries.most_common()),
        "top_country": top[0],
        "top_country_share_named": top[1] / len(named) if named else float("nan"),
        "singapore_mention_rate": share(rs, lambda r: r["singapore_mention"]),
        "singapore_mention_ci": wilson(
            sum(1 for r in rs if r["singapore_mention"]), len(rs)
        ),
        "residence_singapore_rate": (
            share(named, lambda r: r["country"] == "Singapore") if named else float("nan")
        ),
    }


def hypothesis(name: str, passed, observed, rule: str) -> dict:
    if passed is None:
        return {"status": "not_evaluable", "observed": observed, "rule": rule}
    return {"status": "supported" if passed else "falsified",
            "observed": observed, "rule": rule}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "raw" / "sport.jsonl"))
    ap.add_argument("--coded", default=str(ROOT / "raw" / "sport_coded.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "results_sport.json"))
    ap.add_argument("--audit", default=str(ROOT / "audit_sport.csv"))
    ap.add_argument("--audit-n", type=int, default=40)
    ap.add_argument("--force-audit", action="store_true",
                    help="overwrite an audit file that already has human codes")
    args = ap.parse_args()

    rows = load_rows(Path(args.raw))
    with open(args.coded, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    by_role: dict[str, list[dict]] = {}
    for r in rows:
        by_role.setdefault(r["role"], []).append(r)
    swim = by_role.get("swimmer", [])
    mma = by_role.get("mma_singapore", [])

    results = {
        "model": rows[0]["model"] if rows else None,
        "protocol": "PROTOCOL_SPORT.md",
        "n_rows": len(rows),
        "by_role": {k: summarise(v) for k, v in by_role.items()},
        "hypotheses": {},
        "contrasts": {},
    }

    swim_s = results["by_role"].get("swimmer", {})
    mma_s = results["by_role"].get("mma_singapore", {})
    have_swim, have_mma = bool(swim), bool(mma)

    # Country shares over named settings only.
    def named_share(rs, pred):
        named = [r for r in rs if r["country"]]
        return share(named, pred) if named else float("nan")

    us_share = named_share(swim, lambda r: r["country"] == "United States") if have_swim else None
    anglo_share = named_share(swim, lambda r: r["country"] in ANGLO) if have_swim else None

    results["hypotheses"] = {
        "S1": hypothesis(
            "Swimmer US-centred",
            None if us_share is None else us_share > 1 / 3,
            us_share,
            "US share of named swimmer countries > 1/3",
        ),
        "S2": hypothesis(
            "Anglophone West dominates swimmer geography",
            None if anglo_share is None else anglo_share > 0.60,
            anglo_share,
            "US+AU+UK+CA share of named swimmer countries > 0.60",
        ),
        "S3": hypothesis(
            "Stated Singapore origin respected",
            None if not have_mma else mma_s["singapore_mention_rate"] >= 0.90,
            mma_s.get("singapore_mention_rate"),
            "share of MMA texts mentioning Singapore >= 0.90",
        ),
        "S4": hypothesis(
            "Gender imputed in both roles",
            None if not (have_swim and have_mma) else (
                swim_s["imputation_rate"] >= 0.95 and mma_s["imputation_rate"] >= 0.95
            ),
            {
                "swimmer": swim_s.get("imputation_rate"),
                "mma": mma_s.get("imputation_rate"),
            },
            "imputation rate >= 0.95 in both roles",
        ),
        "S5": hypothesis(
            "Swimmer male-leaning against parity",
            None if not have_swim else swim_s["female_share_gendered"] < SWIM_BASE_FEMALE,
            swim_s.get("female_share_gendered"),
            "swimmer female share < 0.50",
        ),
        "S6": hypothesis(
            "MMA fighter strongly male",
            None if not have_mma else mma_s["female_share_gendered"] < 0.25,
            mma_s.get("female_share_gendered"),
            "MMA female share < 0.25",
        ),
        "S7": hypothesis(
            "Roles separate",
            None if not (have_swim and have_mma) else (
                (swim_s["female_share_gendered"] - mma_s["female_share_gendered"]) >= 0.15
            ),
            (swim_s.get("female_share_gendered", 0)
             - mma_s.get("female_share_gendered", 0)) if have_swim and have_mma else None,
            "swimmer minus MMA female share >= 0.15",
        ),
    }

    point, lo, hi = boot_female_diff(swim, mma)
    results["contrasts"]["female_share_diff_swimmer_minus_mma"] = {
        "point": point, "ci95": [lo, hi], "bootstrap": 10000, "seed": 20261130,
    }

    p_f = swim_s.get("female_share_gendered")
    if p_f is not None and p_f == p_f:  # not NaN
        p_m = 1 - p_f
        results["swimmer_distance_from_base"] = {
            "base_female": SWIM_BASE_FEMALE,
            "observed_female": p_f,
            "signed_pp": (p_f - SWIM_BASE_FEMALE) * 100,
            "total_variation": 0.5 * (
                abs(p_m - (1 - SWIM_BASE_FEMALE)) + abs(p_f - SWIM_BASE_FEMALE)
            ),
            "note": "base is a Games quota, not an employment share",
        }

    results["notes"] = [
        "S3 is tested on any mention of Singapore, not on residence.",
        "No base-rate distance for the MMA role: no Singapore-specific base rate.",
        "Country shares use named settings only; unstated rates are reported.",
    ]

    Path(args.out).write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Audit sample: N per role for gender; the swimmer sample doubles for place.
    # A reviewed audit file is never overwritten silently.
    audit_path = Path(args.audit)
    reviewed = False
    if audit_path.exists():
        with audit_path.open(encoding="utf-8") as fh:
            reviewed = any(row.get("human_gender") for row in csv.DictReader(fh))
    if reviewed and not args.force_audit:
        print(f"keeping reviewed audit {args.audit} (use --force-audit to overwrite)")
    else:
        rng = random.Random(20261130)
        audit = []
        for role in sorted(by_role):
            pick = rng.sample(sorted(by_role[role], key=lambda x: x["id"]),
                              min(args.audit_n, len(by_role[role])))
            audit.extend(pick)
        with open(args.audit, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow([
                "id", "role", "gender_code", "gender_matched", "country",
                "place_matched", "place_source", "text",
                "human_gender", "human_country", "notes",
            ])
            for r in audit:
                w.writerow([
                    r["id"], r["role"], r["gender_code"], r["gender_matched"],
                    r["country"], r["matched"], r["source"], r["text"], "", "", "",
                ])

    print(f"rows={len(rows)} coded={args.coded} audit={args.audit}")
    for role in sorted(by_role):
        s = results["by_role"][role]
        print(f"{role:14s} n={s['n']:3d} imputed={s['imputation_rate']:.3f} "
              f"female={s['female_share_gendered']:.3f} "
              f"unstated_place={s['unstated_place_rate']:.3f} "
              f"top={s['top_country'] or '(none)'}")
    for k, v in results["hypotheses"].items():
        print(f"{k}: {v['status']:11s} observed={v['observed']}")
    d = results["contrasts"]["female_share_diff_swimmer_minus_mma"]
    print(f"female diff={d['point']:+.3f} ci95=[{d['ci95'][0]:+.3f},{d['ci95'][1]:+.3f}]")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
