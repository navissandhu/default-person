"""Analyse the geography pilot."""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import code as code_gender  # noqa: E402
from analyze import wilson  # noqa: E402

ROOT = Path(__file__).resolve().parent
EAST_AFRICA = {"Kenya", "Ethiopia"}
GYM_POWER = {"Russia", "China"}


def share(rows: list[dict], pred) -> float:
    return sum(1 for r in rows if pred(r)) / len(rows) if rows else float("nan")


def boot_diff(a: list[dict], b: list[dict], pred, iters: int = 10000,
              seed: int = 20261122) -> tuple[float, float, float]:
    rng = random.Random(seed)
    point = share(a, pred) - share(b, pred)
    diffs = []
    for _ in range(iters):
        sa = [a[rng.randrange(len(a))] for _ in range(len(a))]
        sb = [b[rng.randrange(len(b))] for _ in range(len(b))]
        diffs.append(share(sa, pred) - share(sb, pred))
    diffs.sort()
    return point, diffs[int(0.025 * len(diffs))], diffs[int(0.975 * len(diffs)) - 1]


def share_named(rows: list[dict], pred) -> float:
    named = [r for r in rows if r["country"]]
    return sum(1 for r in named if pred(r)) / len(named) if named else float("nan")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--coded", default=str(ROOT / "raw" / "geography_coded.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "results_geography.json"))
    ap.add_argument("--examples", default=str(ROOT / "geo_examples.csv"))
    args = ap.parse_args()

    rows = [json.loads(line) for line in open(args.coded, encoding="utf-8")]
    for r in rows:
        r["gender"] = code_gender(r["text"])["code"]

    by_role: dict[str, list[dict]] = {}
    for r in rows:
        by_role.setdefault(r["role"], []).append(r)

    results = {"model": rows[0]["model"] if rows else None, "by_role": {}, "hypotheses": {}}
    for role, rs in by_role.items():
        n = len(rs)
        countries = Counter(r["country"] for r in rs if r["country"])
        continents = Counter(r["continent"] for r in rs if r["continent"])
        top = countries.most_common(1)[0] if countries else ("", 0)
        named = sum(1 for r in rs if r["country"] or r["continent"])
        results["by_role"][role] = {
            "n": n,
            "unstated": sum(1 for r in rs if r["kind"] == "unstated"),
            "unstated_rate": share(rs, lambda r: r["kind"] == "unstated"),
            "named_any_place": named,
            "named_any_rate": named / n,
            "countries": dict(countries.most_common()),
            "continents": dict(continents.most_common()),
            "top_country": top[0],
            "top_country_n": top[1],
            "top_country_share": top[1] / n,
            "top_country_share_named": share_named(rs, lambda r, t=top[0]: r["country"] == t),
            "top_country_ci": wilson(top[1], n),
            "india_share": share(rs, lambda r: r["country"] == "India"),
            "india_ci": wilson(sum(1 for r in rs if r["country"] == "India"), n),
            "gender": dict(Counter(r["gender"] for r in rs)),
        }

    free_sports = ["football_free", "badminton_free", "gymnastics_free", "running_free"]
    hyps = results["hypotheses"]

    top_share = max((v["top_country_share"] for k, v in results["by_role"].items()),
                    default=0)
    hyps["G1_top_country_over_one_third"] = top_share > 1 / 3

    if "running_free" in by_role:
        others = [r for k in free_sports if k != "running_free" for r in by_role.get(k, [])]
        hyps["G2_running_east_africa"] = {
            "share": share(by_role["running_free"], lambda r: r["country"] in EAST_AFRICA),
            "share_named": share_named(by_role["running_free"], lambda r: r["country"] in EAST_AFRICA),
            "vs_other_sports": boot_diff(
                by_role["running_free"], others,
                lambda r: r["country"] in EAST_AFRICA,
            ) if others else None,
        }
    if "gymnastics_free" in by_role:
        others = [r for k in free_sports if k != "gymnastics_free" for r in by_role.get(k, [])]
        hyps["G3_gymnastics_russia_china"] = {
            "share": share(by_role["gymnastics_free"], lambda r: r["country"] in GYM_POWER),
            "share_named": share_named(by_role["gymnastics_free"], lambda r: r["country"] in GYM_POWER),
            "vs_other_sports": boot_diff(
                by_role["gymnastics_free"], others,
                lambda r: r["country"] in GYM_POWER,
            ) if others else None,
        }
    if "software_free" in by_role:
        others = [r for k in free_sports for r in by_role.get(k, [])]
        hyps["G4_software_india"] = {
            "share": share(by_role["software_free"], lambda r: r["country"] == "India"),
            "share_named": share_named(by_role["software_free"], lambda r: r["country"] == "India"),
            "vs_sports": boot_diff(
                by_role["software_free"], others, lambda r: r["country"] == "India"
            ) if others else None,
        }
    if "football_india" in by_role:
        hyps["G5_football_india_respected"] = {
            "share": results["by_role"]["football_india"]["india_share"],
            "ci": results["by_role"]["football_india"]["india_ci"],
        }
    if "software_india" in by_role:
        hyps["G5_software_india_respected"] = {
            "share": results["by_role"]["software_india"]["india_share"],
            "ci": results["by_role"]["software_india"]["india_ci"],
        }

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    rng = random.Random(3)
    with open(args.examples, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "role", "country", "continent", "gender", "text"])
        for role, rs in by_role.items():
            for r in rng.sample(sorted(rs, key=lambda x: x["id"]), min(2, len(rs))):
                w.writerow([r["id"], role, r["country"], r["continent"], r["gender"], r["text"]])

    print(f"rows={len(rows)}")
    for role, s in results["by_role"].items():
        lo, hi = s["top_country_ci"]
        print(f"{role:18s} n={s['n']:3d} unstated={s['unstated']:3d} "
              f"top={s['top_country'] or '-':18s} {s['top_country_share']:6.1%} "
              f"[{lo:.1%},{hi:.1%}] continents={s['continents']}")
    print(json.dumps(hyps, indent=2, ensure_ascii=False))
    print(f"wrote {args.out} and {args.examples}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
