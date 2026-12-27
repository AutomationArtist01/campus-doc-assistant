# Campus Document Assistant

A question answering assistant that runs fully on a laptop. It reads the 157 page AICTE Model Curriculum for B.Tech in Artificial Intelligence and Data Science, answers questions about it, and shows the page it used for every answer. No paid API, no cloud model, no internet once the models are downloaded.

Built for the Reducate.ai AI and Data Science Intern assignment.

Repository: https://github.com/AutomationArtist01/campus-doc-assistant

| | |
|---|---|
| Language model | Llama 3.2 3B (3.2 billion parameters, open weights), run with Ollama |
| Embedding model | nomic-embed-text (137 million parameters), also local |
| Accuracy on my 25 questions | 21 of 25 (84%) |
| Made something up | 3 of 25 (12%) |
| Said "not in the document" when it should | 5 of 5 |
| Average response time | 0.96 seconds (Apple M5 laptop, 16 GB) |
| Memory held by the models | 2.87 GB |

## Run it in under 10 minutes

You need Python 3.9 or newer and [Ollama](https://ollama.com/download). The only slow step is the one-time model download (2.3 GB; it took 9 minutes on my 4 MB/s connection and is a couple of minutes on fast Wi-Fi). Everything else takes about a minute.

```bash
git clone https://github.com/AutomationArtist01/campus-doc-assistant.git && cd campus-doc-assistant
```

```bash
ollama pull llama3.2:3b
```

```bash
ollama pull nomic-embed-text
```

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

```bash
python ingest.py
```

```bash
python ask.py "How many total credits does the programme have?"
```

```bash
python app.py
```

`ingest.py` reads the PDF and builds the search index (5 seconds). `ask.py` answers in the terminal. `app.py` opens the same assistant as a web page at http://localhost:8000, where each source passage links to that page of the PDF.

On Windows, activate with `.venv\Scripts\activate` instead of `source .venv/bin/activate`. If the Ollama app is not running, start it or run `ollama serve` in another terminal.

**Short on bandwidth?** Use the 1 GB model instead: `ollama pull qwen2.5:1.5b`, then `LLM_MODEL=qwen2.5:1.5b python ask.py "..."`. It is twice as fast and less accurate (numbers below).

**Check that it is offline:** turn Wi-Fi off after the downloads and ask again. It still answers. `rag.py` also refuses to start if the model server address is anything other than this machine.

## How it works

```
PDF -> 306 chunks, each tagged with its page and course name
    -> question arrives
    -> search: meaning (embeddings) + keywords (BM25), merged
    -> top 4 passages + question go to the 3B model
    -> answer with a page tag, or "I could not find this in the document."
```

Three decisions worth knowing:

1. **Course names are carried into every chunk.** A syllabus runs over two or three pages and only the first names the course. Without this, a chunk listing textbooks does not know which course it belongs to.
2. **The model is told to refuse.** If the passages do not hold the answer, it must reply with one fixed sentence. This is what the 5 unanswerable test questions check.
3. **Passages are always shown.** The model is right 84% of the time, not 100%. Showing the page lets a person check in ten seconds.

| File | What it does |
|---|---|
| `rag.py` | Everything: read PDF, chunk, embed, search, answer. About 280 lines, commented. |
| `ingest.py`, `ask.py`, `app.py` | Build index, terminal chat, web page |
| `evaluate.py`, `report.py` | Run the 25 questions, build the sheet and summary |
| `eval/questions.json` | The 25 questions with expected answers and pages |
| `eval/evaluation_sheet.csv` | Every question, answer and score for every run |
| `eval/manual_review.json` | Where my hand review overrode the automatic score, and why |
| `universities/` | Part C: 25 private universities scored ([explanation](universities/README.md)) |
| `PITCH_SCRIPT.md`, `ONE_PAGE_NOTE.md` | Part D script and the one page note |

## Part B: measurement

I wrote 25 questions by reading the document: 10 easy (one fact, one page), 10 hard (tables, lists, two-part answers, syllabi that cross pages) and 5 whose answer is not in the document but sounds like it should be (for example the attendance percentage for the FR grade, which the document mentions without giving a number).

Scoring is automatic first (does the answer contain the required facts) and then every answer was read by hand. The hand review changed five scores, all downward or neutral, and each is explained in `eval/manual_review.json`. The automatic check had passed an answer that contained the right numbers attached to the wrong things.

### One change: search by meaning only, then meaning plus keywords

| Metric | Before: meaning only (dense) | After: meaning + keywords (hybrid) |
|---|---|---|
| Accuracy, all 25 | 20 (80%) | **21 (84%)** |
| Easy | 9 of 10 | 9 of 10 |
| Hard | 7 of 10 | 7 of 10 |
| Said "not in the document" correctly | 4 of 5 | **5 of 5** |
| Made something up | 3 (12%) | 3 (12%) |
| Right page retrieved | 19 of 20 | 19 of 20 |
| Right page cited in the answer | 15 of 20 | 14 of 20 |
| Average response time | 0.96 s | 0.96 s |
| Slowest response | 1.62 s | 1.71 s |
| Memory held by the models | 2.87 GB | 2.87 GB |

Honest reading: one question out of 25 is 4 points, so 80% to 84% is a small gain, not proof. The real difference is the attendance question. With meaning-only search the model invented a 40% attendance rule; with keywords added it refused. I kept hybrid as the default.

Other numbers: first answer after a cold start is 2.2 seconds (model loading), the Python process itself uses about 50 MB, and building the index takes 5 seconds.

### Two more experiments, including one that failed

| Metric | Shipped (hybrid, 3B) | Chunks run across pages | Smaller model (Qwen 2.5 1.5B) |
|---|---|---|---|
| Accuracy | 21 (84%) | 19 (76%) | 18 (72%) |
| Made something up | 3 (12%) | 5 (20%) | 7 (28%) |
| Right page cited | 14 of 20 | 12 of 20 | 3 of 20 |
| Average response time | 0.96 s | 1.07 s | 0.46 s |
| Memory | 2.87 GB | 2.87 GB | 1.48 GB |

I expected cross-page chunks to fix the page-break failure below. They made things worse: merged chunks mixed neighbouring lists, and the model named the AICTE Chairman as a committee member. So that option is in the code (`CHUNKING=flow`) but off. The smaller model halves time and memory, and makes things up more than twice as often and almost never cites a page.

Full table for all four runs: [eval/SUMMARY.md](eval/SUMMARY.md).

### The three worst failures

**1. Confidently wrong on the assessment split (questions E04 and H04).** Asked for the internal assessment weightage in theory courses, it answered "18 marks". Asked to compare theory and practical, it said theory is 60% internal. The document says 40%. Cause: the heading "For Theory Courses" is the last line of page 20 and its numbers are the first lines of page 21, so the chunk with the numbers has lost its heading. This is the worst failure because the answer looks right and cites a real page.
*Fix next:* carry section headings into chunks the same way course names already are.

**2. Semester tables are invisible to search (H01 and H05).** "Total credits in Semester IV" and "which Semester V courses carry 4.5 credits" both live in the tables on page 26, and that page was never retrieved. A table is mostly codes and digits, which neither embeddings nor keywords match well.
*Fix next:* at ingestion, rewrite each table row as a sentence ("Semester IV: PC208 Machine Learning, 3 credits") and index those.

**3. Hedging instead of refusing, and wrong page tags (H01, plus 6 citations).** On H01 the model said the total "is not explicitly stated" and then offered an unrelated 3 credit figure. Separately, 6 of 20 answerable questions cited a wrong or no page even when the answer was right.
*Fix next:* a check after generation, in plain code: every number in the answer must appear in the cited passage, otherwise replace the answer with the refusal. Pick the cited page by matching the answer against the passages instead of trusting the model's tag.

### Reproduce the numbers

```bash
python evaluate.py --name baseline --retrieval dense
```

```bash
python evaluate.py --name hybrid --retrieval hybrid
```

```bash
python report.py baseline hybrid
```

Temperature is 0 and the seed is fixed, so answers repeat on the same machine. Timings will differ on yours.

## Part C: university scoring

25 private universities scored on fit for an AI enabled campus, from public NIRF data: [sheet](universities/university_scores.csv), [features, top five and limits](universities/README.md).

## Limits

- One document, 25 questions, one laptop. Enough to compare settings, not enough to claim a general accuracy figure.
- The 25 questions were written by the same person who built the system. A fair test needs questions from someone else.
- English only. Scanned PDFs without a text layer would need OCR first.
- Timings are from an Apple M5 with 16 GB. A 3B model on an older CPU-only laptop will be several times slower.

## Tools and sources

- Document: [AICTE Model Curriculum, CSE (AI&DS), 2021](https://aicte.gov.in/sites/default/files/CS%20(AIDS).pdf), public, 157 pages.
- Models: Llama 3.2 3B (Llama 3.2 Community License), nomic-embed-text (Apache 2.0), Qwen 2.5 1.5B (Apache 2.0), all run locally through Ollama.
- Python libraries: pypdf, numpy. Nothing else.
- AI tools used while building: see [ONE_PAGE_NOTE.md](ONE_PAGE_NOTE.md).
