"""
Core of the on-device document assistant.

Everything here talks to ONE place only: the Ollama server on this laptop
(http://localhost:11434). There is no cloud call anywhere in this project.

Pipeline
    PDF -> pages -> chunks -> (embeddings + BM25 index) -> retrieve top passages
        -> small language model answers using only those passages, citing pages.
"""
import json
import math
import os
import re
import time
import urllib.request
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import numpy as np

ROOT = Path(__file__).parent
PDF_PATH = ROOT / "data" / "aicte_aids_model_curriculum.pdf"
INDEX_DIR = ROOT / "index"

# ---- settings (each can be overridden with an environment variable) ----------
LLM_MODEL = os.environ.get("LLM_MODEL", "llama3.2:3b")          # 3.2 billion parameters
EMBED_MODEL = os.environ.get("EMBED_MODEL", "nomic-embed-text")  # 137 million parameters
RETRIEVAL = os.environ.get("RETRIEVAL", "hybrid")                # "dense" or "hybrid"
TOP_K = int(os.environ.get("TOP_K", "4"))                        # passages given to the model
CHUNK_CHARS = int(os.environ.get("CHUNK_CHARS", "1100"))
CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "150"))
CHUNKING = os.environ.get("CHUNKING", "page")                    # "page" or "flow" (see make_chunks)

OLLAMA = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
if not OLLAMA.startswith("http"):
    OLLAMA = "http://" + OLLAMA

# Safety check: refuse to run if the model server is not on this machine.
# This is what makes the "your data never leaves the laptop" claim checkable.
if urlparse(OLLAMA).hostname not in ("localhost", "127.0.0.1", "::1", "0.0.0.0"):
    raise SystemExit(f"OLLAMA_HOST is {OLLAMA}. This assistant only runs against a local model.")

REFUSAL = "I could not find this in the document."

SYSTEM_PROMPT = f"""You answer questions about one document: the AICTE Model Curriculum for B.Tech in Artificial Intelligence and Data Science.
You are given passages from the document. Each passage starts with its page tag, like [p. 15].

Rules:
1. Use only facts written in the passages. Do not use outside knowledge.
2. Answer in one to three short sentences.
3. End the answer with the page tag of the passage you used, copied exactly, like [p. 15].
4. If a passage is tagged with two pages, like [p. 20-21], copy the tag as it is.
5. If the passages do not contain the answer, reply with exactly this sentence and nothing else: {REFUSAL}"""


# ---- talking to the local model server ---------------------------------------
def _post(path, payload, timeout=600):
    req = urllib.request.Request(
        OLLAMA + path,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def embed(texts, kind):
    """Turn texts into vectors. nomic-embed-text expects a task prefix on each text."""
    prefix = "search_document: " if kind == "document" else "search_query: "
    vectors = []
    for i in range(0, len(texts), 32):  # small batches keep memory flat
        batch = [prefix + t for t in texts[i:i + 32]]
        vectors.extend(_post("/api/embed", {"model": EMBED_MODEL, "input": batch})["embeddings"])
    arr = np.array(vectors, dtype=np.float64)
    return arr / np.linalg.norm(arr, axis=1, keepdims=True)  # unit length -> dot product = cosine


# ---- reading and chunking the PDF --------------------------------------------
def read_pages(pdf_path=PDF_PATH):
    """Return [(page_number, text)] using the page number a PDF viewer shows (starts at 1)."""
    from pypdf import PdfReader

    pages = []
    for number, page in enumerate(PdfReader(str(pdf_path)).pages, start=1):
        lines = [ln.strip() for ln in (page.extract_text() or "").splitlines()]
        # Drop the running header and the printed page number: they repeat on every
        # page and would make every chunk look similar to the retriever.
        lines = [ln for ln in lines if ln and not ln.startswith("AICTE Model Curriculum for UG") and not ln.isdigit()]
        pages.append((number, lines))
    return pages


def make_chunks(pages, chunk_chars=CHUNK_CHARS, overlap=CHUNK_OVERLAP, chunking=CHUNKING):
    """
    Split the document into overlapping chunks of about `chunk_chars` characters.

    chunking = "page" : every chunk stops at the end of its page.
    chunking = "flow" : a chunk may run on into the next page, so a rule that starts
                        at the bottom of one page and finishes on the next stays whole.

    A syllabus often continues over two or three pages, and the later pages do not
    repeat the course name. So we remember the last "Course Title" we saw and write
    it at the top of every chunk. Without this, a chunk that lists textbooks has no
    idea which course it belongs to.
    """
    chunks, course = [], ""
    buffer, size = [], 0  # buffer holds (page_number, line)

    def flush():
        body = "\n".join(line for _, line in buffer).strip()
        if len(body) > 40:
            head = f"[Course: {course}]\n" if course else ""
            chunks.append({"id": len(chunks), "page": buffer[0][0], "page_end": buffer[-1][0],
                           "course": course, "text": head + body})

    for number, lines in pages:
        if chunking == "page" and buffer:
            flush()
            buffer, size = [], 0
        for i, line in enumerate(lines):
            if line.startswith("Appendix"):
                course = ""  # the appendices are not part of any course
            m = re.match(r"Course Code\s*:\s*(\S+)", line)
            if m:
                title = ""
                for nxt in lines[i + 1:i + 3]:
                    t = re.match(r"Course Title\s*:\s*(.+)", nxt)
                    if t:
                        title = t.group(1).strip()
                # A new course starts here: close the current chunk first so one
                # chunk never mixes two courses.
                if buffer:
                    flush()
                buffer, size = [], 0
                course = f"{m.group(1)} {title}".strip()
            buffer.append((number, line))
            size += len(line) + 1
            if size >= chunk_chars:
                flush()
                # keep the tail of this chunk as the start of the next one
                tail, kept = [], 0
                for item in reversed(buffer):
                    if kept + len(item[1]) > overlap:
                        break
                    tail.insert(0, item)
                    kept += len(item[1]) + 1
                buffer, size = tail, kept
    if buffer:
        flush()
    return chunks


def page_tag(chunk):
    """[p. 20] for a chunk on one page, [p. 20-21] for one that runs over a page break."""
    if chunk["page_end"] != chunk["page"]:
        return f"[p. {chunk['page']}-{chunk['page_end']}]"
    return f"[p. {chunk['page']}]"


# ---- keyword search (BM25), written out so every line can be explained --------
def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25:
    """Classic keyword ranking: rare words that appear in a short chunk score highest."""

    def __init__(self, texts, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.docs = [Counter(tokenize(t)) for t in texts]
        self.lengths = np.array([sum(d.values()) for d in self.docs], dtype=np.float32)
        self.avg_len = float(self.lengths.mean())
        doc_freq = Counter(word for d in self.docs for word in d)
        n = len(texts)
        self.idf = {w: math.log(1 + (n - df + 0.5) / (df + 0.5)) for w, df in doc_freq.items()}

    def scores(self, query):
        out = np.zeros(len(self.docs), dtype=np.float32)
        for word in set(tokenize(query)):
            if word not in self.idf:
                continue
            for i, doc in enumerate(self.docs):
                tf = doc.get(word, 0)
                if tf:
                    norm = tf + self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avg_len)
                    out[i] += self.idf[word] * tf * (self.k1 + 1) / norm
        return out


# ---- the index ----------------------------------------------------------------
class Index:
    def __init__(self, chunks, vectors):
        self.chunks, self.vectors = chunks, vectors
        self.bm25 = BM25([c["text"] for c in chunks])

    @classmethod
    def build(cls, pdf_path=PDF_PATH, chunk_chars=CHUNK_CHARS, overlap=CHUNK_OVERLAP, chunking=CHUNKING):
        chunks = make_chunks(read_pages(pdf_path), chunk_chars, overlap, chunking)
        vectors = embed([c["text"] for c in chunks], "document")
        return cls(chunks, vectors)

    def save(self, folder=INDEX_DIR):
        folder.mkdir(exist_ok=True)
        (folder / "chunks.json").write_text(json.dumps(self.chunks, ensure_ascii=False))
        np.save(folder / "vectors.npy", self.vectors)

    @classmethod
    def load(cls, folder=INDEX_DIR):
        if not (folder / "chunks.json").exists():
            raise SystemExit("No index found. Run:  python ingest.py")
        return cls(json.loads((folder / "chunks.json").read_text()), np.load(folder / "vectors.npy"))

    def retrieve(self, question, mode=RETRIEVAL, top_k=TOP_K):
        """Return the top_k chunks. mode = 'dense' (meaning only) or 'hybrid' (meaning + keywords)."""
        query = embed([question], "query")[0]
        # Some numpy builds on Apple chips print harmless warnings for this
        # multiplication; the result is correct, so the warnings are silenced.
        with np.errstate(all="ignore"):
            dense = self.vectors @ query
        if mode == "dense":
            order = np.argsort(-dense)[:top_k]
            return [dict(self.chunks[i], score=float(dense[i])) for i in order]

        # Hybrid: rank by meaning, rank by keywords, then merge the two rankings with
        # reciprocal rank fusion. A chunk near the top of either list rises.
        keyword = self.bm25.scores(question)
        fused = np.zeros(len(self.chunks), dtype=np.float32)
        for scores in (dense, keyword):
            for rank, i in enumerate(np.argsort(-scores)[:50]):
                fused[i] += 1.0 / (60 + rank + 1)
        order = np.argsort(-fused)[:top_k]
        return [dict(self.chunks[i], score=float(fused[i])) for i in order]


# ---- answering ----------------------------------------------------------------
def answer(index, question, mode=RETRIEVAL, top_k=TOP_K, model=LLM_MODEL):
    t0 = time.perf_counter()
    passages = index.retrieve(question, mode, top_k)
    t1 = time.perf_counter()

    context = "\n\n".join(f"{page_tag(p)}\n{p['text']}" for p in passages)
    reply = _post("/api/chat", {
        "model": model,
        "stream": False,
        "options": {"temperature": 0, "seed": 0, "num_ctx": 4096, "num_predict": 200},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"{context}\n\nQuestion: {question}"},
        ],
    })
    t2 = time.perf_counter()

    text = reply["message"]["content"].strip()
    refused = "could not find this in the document" in text.lower()
    if refused:
        text = REFUSAL  # drop anything the model added after the refusal sentence
    cited = set()
    if not refused:
        for first, last in re.findall(r"p\.?\s*(\d+)(?:\s*-\s*(\d+))?", text):
            cited.update(range(int(first), int(last or first) + 1))
    cited = sorted(cited)
    return {
        "question": question,
        "answer": text,
        "refused": refused,
        "cited_pages": cited,
        "passages": passages,
        "retrieve_seconds": round(t1 - t0, 3),
        "generate_seconds": round(t2 - t1, 3),
        "total_seconds": round(t2 - t0, 3),
        "output_tokens": reply.get("eval_count", 0),
    }


def loaded_model_memory_gb():
    """Memory Ollama reports for the models it currently holds (language model + embedder)."""
    req = urllib.request.Request(OLLAMA + "/api/ps")
    with urllib.request.urlopen(req, timeout=10) as resp:
        models = json.loads(resp.read()).get("models", [])
    return {m["name"]: round(m["size"] / 1e9, 2) for m in models}
