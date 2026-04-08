"""
routers/rag.py — Document ingestion and RAG-powered Q&A endpoints
"""
import os
import aiofiles
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel

from services.rag_service import ingest_pdf, ingest_url, retrieve_context, rag_query

router = APIRouter()
UPLOAD_DIR = "./data/uploads"


class URLIngestRequest(BaseModel):
    url: str


class RAGQueryRequest(BaseModel):
    query: str
    session_id: str = "default"
    k: int = 4


@router.post("/ingest/pdf")
async def ingest_pdf_endpoint(
    file: UploadFile = File(...),
):
    """Upload and index a PDF document."""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    content = await file.read()
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    result = await ingest_pdf(file_path, source_name=file.filename)
    return {"status": "ingested", **result}


@router.post("/ingest/url")
async def ingest_url_endpoint(req: URLIngestRequest):
    """Scrape and index a web URL."""
    result = await ingest_url(req.url)
    return {"status": "ingested", **result}


@router.post("/query")
async def rag_query_endpoint(req: RAGQueryRequest):
    """RAG-powered Q&A with source attribution."""
    result = await rag_query(req.query, req.session_id)
    return result


@router.post("/retrieve")
async def retrieve_endpoint(req: RAGQueryRequest):
    """Raw semantic retrieval — returns top-k chunks without LLM."""
    chunks = await retrieve_context(req.query, k=req.k)
    return {"query": req.query, "results": chunks}
