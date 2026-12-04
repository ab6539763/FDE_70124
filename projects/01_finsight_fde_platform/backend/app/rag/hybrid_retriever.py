"""Real Hybrid RAG Retriever: Chinese Dual-Granularity Tokenizer + BM25 + NumPy TF-IDF Vector + RRF."""

from __future__ import annotations

from dataclasses import dataclass
import math
import re
import numpy as np
from rank_bm25 import BM25Okapi
from sqlalchemy.orm import Session

from app.db.models import KnowledgeDocument


FINANCE_TERMS = [
    "宁德时代", "新能源", "营业收入", "归母净利润", "净利润", "ROE", "毛利率", "资产负债率",
    "经营活动", "现金流", "碳酸锂", "储能", "半导体", "先进封装", "CoWoS", "HBM", "算力芯片",
    "国产替代", "城商行", "不良贷款率", "拨备覆盖率", "核心一级资本充足率", "流动性覆盖率",
    "LCR", "净息差", "NIM", "证监会", "合规红线", "保本", "刚性兑付", "关联交易", "资金占用",
    "独立董事", "信息披露", "量化", "压力测试", "VaR", "杠杆率", "HITL", "人工复核",
]


def tokenize_zh_en(text: str) -> list[str]:
    """Dual-granularity Chinese + English tokenizer combining domain dictionary and bigrams."""
    if not text:
        return []
    tokens: list[str] = []
    # 1. Domain dictionary exact boosts
    for term in FINANCE_TERMS:
        if term.lower() in text.lower():
            tokens.append(term.lower())

    # 2. Alphanumeric words / numbers
    for m in re.findall(r"[A-Za-z0-9]+(?:\.[0-9]+)?", text):
        tokens.append(m.lower())

    # 3. Chinese characters & bigrams
    zh_runs = re.findall(r"[\u4e00-\u9fff]+", text)
    for run in zh_runs:
        if len(run) == 1:
            tokens.append(run)
        else:
            for ch in run:
                tokens.append(ch)
            for i in range(len(run) - 1):
                tokens.append(run[i : i + 2])
    return tokens


@dataclass
class ChunkRecord:
    chunk_id: str
    doc_code: str
    doc_title: str
    category: str
    section: str
    page_ref: str
    text: str


@dataclass
class RetrievalHit:
    chunk: ChunkRecord
    bm25_score: float
    vector_score: float
    rrf_score: float
    bm25_rank: int
    vector_rank: int


class HybridRetriever:
    """In-memory hybrid index rebuilt cleanly from SQLAlchemy KnowledgeDocument rows."""

    def __init__(self, chunks: list[ChunkRecord]) -> None:
        self.chunks = chunks
        self.tokenized_docs = [tokenize_zh_en(f"{c.doc_title} {c.section} {c.text}") for c in chunks]
        self.bm25 = BM25Okapi(self.tokenized_docs) if self.tokenized_docs else None

        # Build TF-IDF L2-normalized dense matrix
        vocab: dict[str, int] = {}
        for doc_toks in self.tokenized_docs:
            for t in doc_toks:
                if t not in vocab:
                    vocab[t] = len(vocab)
        self.vocab = vocab

        n_docs = len(chunks)
        n_vocab = len(vocab)
        if n_docs == 0 or n_vocab == 0:
            self.idf = np.zeros(0, dtype=np.float32)
            self.doc_matrix = np.zeros((0, 0), dtype=np.float32)
            return

        df = np.zeros(n_vocab, dtype=np.float32)
        tf = np.zeros((n_docs, n_vocab), dtype=np.float32)
        for d_idx, doc_toks in enumerate(self.tokenized_docs):
            seen = set()
            for t in doc_toks:
                v_idx = vocab[t]
                tf[d_idx, v_idx] += 1.0
                seen.add(v_idx)
            for v_idx in seen:
                df[v_idx] += 1.0

        self.idf = np.log((n_docs + 1.0) / (df + 1.0)) + 1.0
        tfidf = tf * self.idf
        norms = np.linalg.norm(tfidf, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.doc_matrix = tfidf / norms

    @classmethod
    def from_db(cls, db: Session) -> "HybridRetriever":
        docs = db.query(KnowledgeDocument).order_by(KnowledgeDocument.id.asc()).all()
        chunks: list[ChunkRecord] = []
        for d in docs:
            # Split long documents into overlapping sentence-aligned chunks if > 260 chars
            raw = d.content.strip()
            if len(raw) <= 280:
                chunks.append(
                    ChunkRecord(
                        chunk_id=f"{d.doc_code}#C1",
                        doc_code=d.doc_code,
                        doc_title=d.title,
                        category=d.category,
                        section=d.section,
                        page_ref=d.page_ref,
                        text=raw,
                    )
                )
            else:
                parts = [p.strip() for p in re.split(r"(?<=[。；])", raw) if p.strip()]
                cur = ""
                idx = 1
                for sent in parts:
                    if len(cur) + len(sent) > 220 and cur:
                        chunks.append(
                            ChunkRecord(
                                chunk_id=f"{d.doc_code}#C{idx}",
                                doc_code=d.doc_code,
                                doc_title=d.title,
                                category=d.category,
                                section=d.section,
                                page_ref=d.page_ref,
                                text=cur,
                            )
                        )
                        idx += 1
                        cur = sent
                    else:
                        cur += sent
                if cur:
                    chunks.append(
                        ChunkRecord(
                            chunk_id=f"{d.doc_code}#C{idx}",
                            doc_code=d.doc_code,
                            doc_title=d.title,
                            category=d.category,
                            section=d.section,
                            page_ref=d.page_ref,
                            text=cur,
                        )
                    )
        return cls(chunks)

    def search(self, query: str, top_k: int = 4, rrf_k: int = 60) -> list[RetrievalHit]:
        if not self.chunks or self.bm25 is None:
            return []
        q_toks = tokenize_zh_en(query)
        if not q_toks:
            return []

        bm25_scores = np.array(self.bm25.get_scores(q_toks), dtype=np.float32)

        q_vec = np.zeros(len(self.vocab), dtype=np.float32)
        for t in q_toks:
            if t in self.vocab:
                q_vec[self.vocab[t]] += 1.0
        q_vec = q_vec * self.idf
        q_norm = float(np.linalg.norm(q_vec))
        if q_norm > 0:
            q_vec = q_vec / q_norm
            vec_scores = self.doc_matrix @ q_vec
        else:
            vec_scores = np.zeros(len(self.chunks), dtype=np.float32)

        bm25_order = np.argsort(-bm25_scores)
        vec_order = np.argsort(-vec_scores)

        bm25_ranks = {int(doc_i): r + 1 for r, doc_i in enumerate(bm25_order)}
        vec_ranks = {int(doc_i): r + 1 for r, doc_i in enumerate(vec_order)}

        hits: list[RetrievalHit] = []
        for idx, chunk in enumerate(self.chunks):
            b_rank = bm25_ranks[idx]
            v_rank = vec_ranks[idx]
            rrf = (1.0 / (rrf_k + b_rank)) + (1.0 / (rrf_k + v_rank))
            hits.append(
                RetrievalHit(
                    chunk=chunk,
                    bm25_score=round(float(bm25_scores[idx]), 4),
                    vector_score=round(float(vec_scores[idx]), 4),
                    rrf_score=round(float(rrf), 5),
                    bm25_rank=b_rank,
                    vector_rank=v_rank,
                )
            )

        hits.sort(key=lambda h: (h.rrf_score, h.vector_score, h.bm25_score), reverse=True)
        return hits[:top_k]
