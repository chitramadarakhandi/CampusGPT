"""CampusGPT core: PDF -> chunks -> embeddings -> FAISS -> local LLM answer with page citations."""
import re
import time

import faiss
import fitz  # PyMuPDF
import ollama
from sentence_transformers import SentenceTransformer

LLM = "qwen2.5:1.5b"
EMBEDDER = "sentence-transformers/all-MiniLM-L6-v2"
NOT_FOUND = "I could not find this in the document."
MIN_SCORE = 0.25  # cosine similarity below this = nothing relevant, so do not call the LLM

PROMPT = """You answer questions about a university document.
Use ONLY the passages below. Do not use outside knowledge and do not guess.
If the passages do not contain the answer, reply with exactly: NOT_FOUND
Otherwise answer in at most 3 sentences and end with the page you used, like [p. 12].

{context}

Question: {question}
Answer:"""


def read_pages(pdf):
    """Return [(page_label, text)]. Uses the printed 'Page | N' number when the page has one."""
    doc = fitz.open(stream=pdf, filetype="pdf") if isinstance(pdf, bytes) else fitz.open(pdf)
    pages = []
    for number, page in enumerate(doc, start=1):
        text = page.get_text("text", sort=True)
        printed = re.search(r"Page\s*\|\s*(\d+)", text)
        label = int(printed.group(1)) if printed else number
        pages.append({"pdf_page": number, "page": label, "text": re.sub(r"[ \t]+", " ", text)})
    return pages


def chunk(pages, size, overlap=150):
    chunks = []
    for p in pages:
        text = p["text"].strip()
        for start in range(0, len(text), size - overlap):
            piece = text[start:start + size]
            if len(piece) > 60:  # skip near-empty scraps
                chunks.append({"page": p["page"], "pdf_page": p["pdf_page"], "text": piece})
    return chunks


class CampusGPT:
    def __init__(self, pdf, chunk_size=1200, top_k=4):
        self.top_k = top_k
        try:  # use the cached copy so the app starts with Wi-Fi off
            self.embedder = SentenceTransformer(EMBEDDER, local_files_only=True)
        except Exception:  # first run only: download it
            self.embedder = SentenceTransformer(EMBEDDER)
        self.pages = read_pages(pdf)
        self.chunks = chunk(self.pages, chunk_size)
        if not self.chunks:
            raise ValueError("No text found. This looks like a scanned PDF.")
        vectors = self.embedder.encode([c["text"] for c in self.chunks], normalize_embeddings=True)
        self.index = faiss.IndexFlatIP(vectors.shape[1])  # inner product on unit vectors = cosine
        self.index.add(vectors)

    def retrieve(self, question):
        query = self.embedder.encode([question], normalize_embeddings=True)
        scores, ids = self.index.search(query, self.top_k)
        return [dict(self.chunks[i], score=float(s)) for s, i in zip(scores[0], ids[0]) if i >= 0]

    def ask(self, question):
        start = time.perf_counter()
        hits = self.retrieve(question)
        answer = NOT_FOUND
        if hits and hits[0]["score"] >= MIN_SCORE:
            context = "\n\n".join(f"[p. {h['page']}]\n{h['text']}" for h in hits)
            reply = ollama.generate(
                model=LLM,
                prompt=PROMPT.format(context=context, question=question),
                options={"temperature": 0, "num_ctx": 4096, "num_predict": 200},
            )["response"].strip()
            if "NOT_FOUND" not in reply and "NOT FOUND" not in reply.upper():
                answer = reply
        refused = answer == NOT_FOUND
        cited = []
        if not refused:
            retrieved = [h["page"] for h in hits]
            # keep only page numbers that were really retrieved, so a citation cannot be invented
            cited = [int(n) for n in re.findall(r"p\.\s*(\d+)", answer) if int(n) in retrieved]
            cited = list(dict.fromkeys(cited)) or [retrieved[0]]
            answer = re.sub(r"\[p\.\s*(\d+)\]",
                            lambda m: m.group(0) if int(m.group(1)) in retrieved else "", answer).strip()
        return {"answer": answer, "refused": refused, "cited": cited,
                "passages": hits, "seconds": time.perf_counter() - start}
