"""
Build the evaluation sheet and the before/after summary from saved runs.

    python report.py                      # every run found in eval/results
    python report.py baseline hybrid      # only these runs, in this order

Writes eval/evaluation_sheet.csv (one row per question per run) and eval/SUMMARY.md.
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent / "eval"
review_file = HERE / "manual_review.json"
review = json.loads(review_file.read_text()) if review_file.exists() else {}

names = sys.argv[1:] or sorted(p.stem for p in (HERE / "results").glob("*.json"))
runs = [json.loads((HERE / "results" / f"{n}.json").read_text()) for n in names]


def final(run, row):
    """Apply the hand correction, if there is one, on top of the automatic score."""
    fix = review.get(run["name"], {}).get(row["id"], {})
    correct = fix.get("correct", row["correct"])
    if row["level"] == "unanswerable":
        made_up = not correct
    else:
        made_up = fix.get("made_up", (not row["refused"]) and not correct)
    return correct, made_up, fix.get("note", "")


def pct(part, whole):
    return f"{part}/{whole} ({100 * part / whole:.0f}%)"


summary = []
with open(HERE / "evaluation_sheet.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["run", "id", "level", "question", "expected_answer", "expected_pages", "model_answer",
                     "pages_cited", "pages_retrieved", "seconds", "auto_score", "final_score",
                     "made_something_up", "right_page_retrieved", "right_page_cited", "reviewer_note"])
    for run in runs:
        stats = {"correct": 0, "made_up": 0, "easy": 0, "hard": 0, "unanswerable": 0,
                 "hit": 0, "cite": 0, "answerable": 0}
        for row in run["rows"]:
            correct, made_up, note = final(run, row)
            stats["correct"] += correct
            stats["made_up"] += made_up
            stats[row["level"]] += correct
            if row["level"] != "unanswerable":
                stats["answerable"] += 1
                stats["hit"] += bool(row["retrieval_hit"])
                stats["cite"] += bool(row["citation_ok"])
            writer.writerow([run["name"], row["id"], row["level"], row["question"], row["expected"],
                             " ".join(map(str, row["expected_pages"])), row["answer"],
                             " ".join(map(str, row["cited_pages"])), " ".join(map(str, row["retrieved_pages"])),
                             row["seconds"], int(row["correct"]), int(correct), int(made_up),
                             "" if row["retrieval_hit"] is None else int(row["retrieval_hit"]),
                             "" if row["citation_ok"] is None else int(row["citation_ok"]), note])
        summary.append((run, stats))

lines = ["# Evaluation summary", "",
         "25 questions written by hand: 10 easy, 10 hard, 5 whose answer is not in the document.", "",
         "| Metric | " + " | ".join(r["name"] for r, _ in summary) + " |",
         "|---|" + "---|" * len(summary)]


def line(label, fn):
    lines.append(f"| {label} | " + " | ".join(fn(r, s) for r, s in summary) + " |")


line("Language model", lambda r, s: r["settings"]["model"])
line("Retrieval method", lambda r, s: r["settings"]["retrieval"])
line("Chunking", lambda r, s: {"page": "stops at page end", "flow": "runs across pages"}[r["settings"]["chunking"]])
line("Chunk size (characters) / chunks", lambda r, s: f"{r['settings']['chunk_chars']} / {r['settings']['chunks']}")
line("Accuracy, all 25", lambda r, s: pct(s["correct"], 25))
line("Accuracy, easy", lambda r, s: pct(s["easy"], 10))
line("Accuracy, hard", lambda r, s: pct(s["hard"], 10))
line("Correctly said \"not in the document\"", lambda r, s: pct(s["unanswerable"], 5))
line("Made something up", lambda r, s: pct(s["made_up"], 25))
line("Right page retrieved (answerable questions)", lambda r, s: pct(s["hit"], s["answerable"]))
line("Right page cited (answerable questions)", lambda r, s: pct(s["cite"], s["answerable"]))
line("Average response time", lambda r, s: f"{r['avg_seconds']} s")
line("Median / slowest response", lambda r, s: f"{r['median_seconds']} s / {r['max_seconds']} s")


def memory(run, stats):
    """Memory of the two models this run used (other models may still be loaded from earlier runs)."""
    used = {k: v for k, v in run["model_memory_gb"].items()
            if k.startswith(run["settings"]["model"]) or k.startswith(run["settings"]["embed_model"])}
    return f"{sum(used.values()):.2f} GB (" + " + ".join(f"{k.split(':')[0]} {v}" for k, v in used.items()) + ")"


line("Memory held by the models", memory)

(HERE / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
