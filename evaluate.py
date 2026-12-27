"""
Run the 25 test questions and save every answer with its score.

    python evaluate.py --name baseline --retrieval dense
    python evaluate.py --name hybrid   --retrieval hybrid

How a question is scored
    answerable   : correct if the model answered AND the answer contains every required
                   fact from eval/questions.json ("must").
    unanswerable : correct if the model said it could not find the answer.
    made up      : the model gave a confident answer that is wrong (answerable question),
                   or gave any answer at all (unanswerable question).
The automatic score is a first pass. Every answer was then read by hand; corrections
live in eval/manual_review.json and are applied by report.py.
"""
import argparse
import json
import re
import statistics
import time
from pathlib import Path

import rag

HERE = Path(__file__).parent / "eval"


def contains(answer_text, fact):
    """True if `fact` appears in the answer. Numbers must match whole, so 15 does not match 150."""
    if re.fullmatch(r"[\d.]+", fact):
        return re.search(rf"(?<![\d.]){re.escape(fact)}(?!\d|\.\d)", answer_text) is not None
    return fact in answer_text


def grade(question, result):
    text = " ".join(result["answer"].lower().split())
    answerable = question["level"] != "unanswerable"
    if answerable:
        has_facts = all(any(contains(text, alt) for alt in group) for group in question["must"])
        has_wrong = any(bad in text for bad in question.get("must_not", []))
        correct = (not result["refused"]) and has_facts and not has_wrong
        made_up = (not result["refused"]) and not correct
    else:
        correct = result["refused"]
        made_up = not result["refused"]
    retrieved_pages = [n for p in result["passages"] for n in range(p["page"], p["page_end"] + 1)]
    return {
        "correct": correct,
        "made_up": made_up,
        "refused": result["refused"],
        # Did search put a right page in front of the model? Separates search failures from model failures.
        "retrieval_hit": any(p in question["pages"] for p in retrieved_pages) if answerable else None,
        "citation_ok": any(p in question["pages"] for p in result["cited_pages"]) if answerable else None,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True, help="label for this run, e.g. baseline")
    parser.add_argument("--retrieval", default=rag.RETRIEVAL, choices=["dense", "hybrid"])
    parser.add_argument("--model", default=rag.LLM_MODEL)
    parser.add_argument("--top-k", type=int, default=rag.TOP_K)
    parser.add_argument("--chunking", default=rag.CHUNKING, choices=["page", "flow"])
    args = parser.parse_args()

    questions = json.loads((HERE / "questions.json").read_text())
    # Build the index fresh (a few seconds) so the run always matches its settings.
    index = rag.Index.build(chunking=args.chunking)

    # First call loads the model into memory. Time it separately so it does not
    # inflate the average response time.
    t = time.perf_counter()
    rag.answer(index, "What is this document about?", args.retrieval, args.top_k, args.model)
    cold_start = round(time.perf_counter() - t, 2)

    rows = []
    for q in questions:
        result = rag.answer(index, q["question"], args.retrieval, args.top_k, args.model)
        g = grade(q, result)
        rows.append({
            **{k: q[k] for k in ("id", "level", "question", "expected")},
            "expected_pages": q["pages"],
            "answer": result["answer"],
            "cited_pages": result["cited_pages"],
            "retrieved_pages": [rag.page_tag(p)[4:-1] for p in result["passages"]],
            "seconds": result["total_seconds"],
            "output_tokens": result["output_tokens"],
            **g,
        })
        print(f"{q['id']} {'OK  ' if g['correct'] else 'FAIL'} {result['total_seconds']:5.1f}s  {result['answer'][:90]!r}")

    times = [r["seconds"] for r in rows]
    out = {
        "name": args.name,
        "settings": {"model": args.model, "retrieval": args.retrieval, "top_k": args.top_k,
                     "chunking": args.chunking, "chunk_chars": rag.CHUNK_CHARS, "chunk_overlap": rag.CHUNK_OVERLAP,
                     "embed_model": rag.EMBED_MODEL, "chunks": len(index.chunks)},
        "cold_start_seconds": cold_start,
        "avg_seconds": round(statistics.mean(times), 2),
        "median_seconds": round(statistics.median(times), 2),
        "max_seconds": round(max(times), 2),
        "model_memory_gb": rag.loaded_model_memory_gb(),
        "rows": rows,
    }
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / f"{args.name}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    right = sum(r["correct"] for r in rows)
    print(f"\n{args.name}: {right}/25 correct (automatic score), avg {out['avg_seconds']} s, "
          f"memory {out['model_memory_gb']}")
    print("Now read the answers, record corrections in eval/manual_review.json, then run: python report.py")


if __name__ == "__main__":
    main()
