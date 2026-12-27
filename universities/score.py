"""
Score private universities on how well they fit an AI enabled campus.

    python universities/score.py

Reads universities/data.json (public data, one source link per value) and writes
universities/university_scores.csv. Every feature is turned into a 0 to 1 score,
multiplied by its weight, and added up to a fit score out of 100.

The question this sheet answers is NOT "which university is best". It is
"which university has the most to gain from buying, and is likely to buy".
"""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).parent
rows = json.loads((HERE / "data.json").read_text())

WEIGHTS = {
    "cohort": 30,      # B.Tech students graduating per year: size of the deal and of the impact
    "placement": 25,   # share of the B.Tech batch neither placed nor in higher studies: the pain job preparation solves
    "salary": 15,      # low median salary: room to show a visible result
    "partner": 10,     # already runs an AI programme with an outside company: proven buyer
    "ranking": 10,     # NIRF engineering band 51 to 200: under pressure to climb
    "young": 10,       # became a university in 2008 or later: fewer legacy systems
}

# Only universities with complete placement and rank data can be scored fairly.
usable = [r for r in rows if r["btech_graduating"] and r["btech_median_salary_lpa"] and r["nirf_engineering_rank"]]
skipped = [r["name"] for r in rows if r not in usable]


def scale(value, low, high):
    """Place value on a 0 to 1 line between the lowest and highest seen."""
    return (value - low) / (high - low)


cohorts = [math.log(r["btech_graduating"]) for r in usable]   # log: 4,000 is not 10x as good as 400


def unplaced_pct(r):
    """Students who graduated but were neither placed nor went on to higher studies."""
    left = r["btech_graduating"] - r["btech_placed"] - (r["btech_higher_studies"] or 0)
    return round(100 * left / r["btech_graduating"], 1)


gaps = [unplaced_pct(r) for r in usable]
salaries = [r["btech_median_salary_lpa"] for r in usable]


def ranking_score(rank):
    """Mid-table universities gain the most from a ranking push. Top 50 need it least."""
    if rank == "not ranked":
        return 0.5
    low = int(rank.split("-")[0])
    if low <= 50:
        return 0.25
    if low <= 100:
        return 0.75
    if low <= 200:
        return 1.0
    return 0.6


for r in usable:
    year = r["year_established_as_university"]
    r["f"] = {
        "cohort": scale(math.log(r["btech_graduating"]), min(cohorts), max(cohorts)),
        "placement": scale(unplaced_pct(r), min(gaps), max(gaps)),
        "salary": 1 - scale(r["btech_median_salary_lpa"], min(salaries), max(salaries)),
        "partner": 1.0 if r["named_industry_partner_for_ai_program"] else 0.0,
        "ranking": ranking_score(r["nirf_engineering_rank"]),
        "young": 1.0 if year >= 2008 else 0.5,
    }
    # Confidence discount: where the placement numbers come from an aggregator and
    # could not be checked against the university's own NIRF file, they count half.
    if r["confidence"] == "low":
        r["f"]["placement"] *= 0.5
        r["f"]["salary"] *= 0.5
    r["score"] = round(sum(WEIGHTS[k] * v for k, v in r["f"].items()), 1)

usable.sort(key=lambda r: -r["score"])

with open(HERE / "university_scores.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["rank", "university", "state", "fit_score_100",
                "btech_graduating_per_year", "btech_placed", "btech_higher_studies", "btech_unplaced_pct", "btech_median_salary_lpa", "placement_data_year",
                "ai_partner_named", "nirf_engineering_2025", "nirf_university_2025", "naac_grade", "university_since",
                "offers_btech_ai", "pts_cohort_30", "pts_placement_25", "pts_salary_15", "pts_partner_10",
                "pts_ranking_10", "pts_young_10", "data_confidence", "caveat", "placement_source", "rank_source",
                "ai_programme_source"])
    for i, r in enumerate(usable[:25], 1):
        s = r["sources"]
        w.writerow([i, r["name"], r["state"], r["score"], r["btech_graduating"], r["btech_placed"], r["btech_higher_studies"], unplaced_pct(r),
                    r["btech_median_salary_lpa"], r["btech_salary_year"], r["named_industry_partner_for_ai_program"] or "none found",
                    r["nirf_engineering_rank"], r["nirf_university_rank"] or "not found", r["naac_grade"],
                    r["year_established_as_university"],
                    {True: "yes", False: "no", None: "not verified"}[r["offers_btech_ai_ds"]],
                    *[round(WEIGHTS[k] * r["f"][k], 1) for k in WEIGHTS],
                    r["confidence"], r["caveat"], s["placement"], s["rank"], s["ai_programme"]])

print(f"Scored {len(usable)} universities. Left out for incomplete public data: {', '.join(skipped)}\n")
for i, r in enumerate(usable[:25], 1):
    print(f"{i:2}. {r['score']:5.1f}  {r['name'][:44]:44} grad {r['btech_graduating']:5} unplaced {unplaced_pct(r):5.1f}%  "
          f"median {r['btech_median_salary_lpa']:4} LPA  {r['confidence']}")
