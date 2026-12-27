"""Read the PDF, split it into chunks, embed them locally and save the index.  Usage: python ingest.py"""
import time

from rag import CHUNK_CHARS, CHUNK_OVERLAP, CHUNKING, EMBED_MODEL, PDF_PATH, Index

start = time.perf_counter()
index = Index.build()
index.save()
pages = {c["page"] for c in index.chunks}
print(f"Document : {PDF_PATH.name}")
print(f"Pages with text : {len(pages)}   Chunks : {len(index.chunks)} "
      f"(about {CHUNK_CHARS} characters each, {CHUNK_OVERLAP} overlap, chunking: {CHUNKING})")
print(f"Embedded locally with {EMBED_MODEL} in {time.perf_counter() - start:.1f} seconds")
print("Index saved to ./index  ->  now run:  python ask.py \"How many total credits is the programme?\"")
