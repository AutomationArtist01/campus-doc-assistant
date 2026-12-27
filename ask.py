"""
Ask one question from the terminal, or start a chat if no question is given.

    python ask.py "How many total credits is the programme?"
    python ask.py
"""
import sys

from rag import LLM_MODEL, RETRIEVAL, Index, answer, page_tag


def show(result):
    print("\nAnswer:", result["answer"])
    print(f"({result['total_seconds']} s on this laptop, model {LLM_MODEL}, retrieval {RETRIEVAL})\n")
    print("Passages the assistant was given:")
    for n, p in enumerate(result["passages"], 1):
        mark = "  <- cited in the answer" if set(range(p["page"], p["page_end"] + 1)) & set(result["cited_pages"]) else ""
        preview = " ".join(p["text"].split())[:220]
        print(f"  {n}. {page_tag(p)}{mark}\n     {preview}...")
    print()


index = Index.load()
if len(sys.argv) > 1:
    show(answer(index, " ".join(sys.argv[1:])))
else:
    print("Ask about the AICTE AI&DS model curriculum. Empty line to quit.")
    while True:
        question = input("> ").strip()
        if not question:
            break
        show(answer(index, question))
