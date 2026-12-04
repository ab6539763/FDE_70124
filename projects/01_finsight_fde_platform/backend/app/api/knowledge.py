"""Knowledge Studio endpoints for listing, ingesting, and debugging Hybrid RAG retrieval."""

from __future__ import annotations

import time
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import DemoUser, get_current_user
from app.core.telemetry import record_audit_event
from app.db.database import get_db
from app.db.models import KnowledgeDocument
from app.models.schemas import KnowledgeCreateRequest, KnowledgeSearchRequest
from app.rag.hybrid_retriever import HybridRetriever


router = APIRouter(prefix="/api/v1/knowledge", tags=["Knowledge Studio"])


@router.get("/docs")
def list_documents(
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    docs = db.query(KnowledgeDocument).order_by(KnowledgeDocument.id.asc()).all()
    return [
        {
            "id": d.id,
            "doc_code": d.doc_code,
            "title": d.title,
            "category": d.category,
            "section": d.section,
            "page_ref": d.page_ref,
            "content": d.content,
            "created_at": d.created_at.isoformat() if d.created_at else "",
        }
        for d in docs
    ]


@router.post("/docs")
def create_document(
    req: KnowledgeCreateRequest,
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    exists = db.query(KnowledgeDocument).filter(KnowledgeDocument.doc_code == req.doc_code).first()
    if exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"文档编号 {req.doc_code} 已存在",
        )
    doc = KnowledgeDocument(
        doc_code=req.doc_code,
        title=req.title,
        category=req.category,
        section=req.section,
        page_ref=req.page_ref,
        content=req.content,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    record_audit_event(
        db,
        trace_id=f"tr-kb-{uuid.uuid4().hex[:8]}",
        username=user.username,
        role=user.role,
        endpoint="/api/v1/knowledge/docs",
        latency_ms=4.0,
        detail=f"ingested={req.doc_code}",
    )
    return {
        "id": doc.id,
        "doc_code": doc.doc_code,
        "title": doc.title,
        "category": doc.category,
        "section": doc.section,
        "page_ref": doc.page_ref,
        "content": doc.content,
    }


@router.post("/search")
def search_knowledge(
    req: KnowledgeSearchRequest,
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    t0 = time.perf_counter()
    retriever = HybridRetriever.from_db(db)
    hits = retriever.search(req.query, top_k=req.top_k)
    lat = round((time.perf_counter() - t0) * 1000, 2)

    record_audit_event(
        db,
        trace_id=f"tr-rag-{uuid.uuid4().hex[:8]}",
        username=user.username,
        role=user.role,
        endpoint="/api/v1/knowledge/search",
        latency_ms=lat,
        detail=f"rag_query={req.query[:60]}, hits={len(hits)}",
    )
    return {
        "query": req.query,
        "total_chunks": len(retriever.chunks),
        "latency_ms": lat,
        "hits": [
            {
                "chunk_id": h.chunk.chunk_id,
                "doc_code": h.chunk.doc_code,
                "doc_title": h.chunk.doc_title,
                "category": h.chunk.category,
                "section": h.chunk.section,
                "page_ref": h.chunk.page_ref,
                "text": h.chunk.text,
                "bm25_score": h.bm25_score,
                "vector_score": h.vector_score,
                "rrf_score": h.rrf_score,
                "bm25_rank": h.bm25_rank,
                "vector_rank": h.vector_rank,
            }
            for h in hits
        ],
    }
