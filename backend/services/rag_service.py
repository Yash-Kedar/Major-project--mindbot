"""
services/rag_service.py — RAG pipeline: ingest documents, build FAISS index, retrieve context
"""
import os
from pathlib import Path
from typing import Optional

from langchain_community.document_loaders import PyPDFLoader, WebBaseLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain.schema import Document

from config import get_settings

settings = get_settings()

# Singleton vectorstore (loaded once, mutated on ingest)
_vectorstore: Optional[FAISS] = None
_embeddings = None


def _get_embeddings():
    global _embeddings
    if _embeddings is None:
        if settings.llm_provider.lower() == "ollama":
            _embeddings = OllamaEmbeddings(
                model=settings.ollama_embedding_model,
                base_url=settings.ollama_base_url,
            )
        else:
            _embeddings = OpenAIEmbeddings(
                model=settings.embedding_model,
                openai_api_key=settings.openai_api_key,
            )
    return _embeddings


def _get_vectorstore() -> Optional[FAISS]:
    global _vectorstore
    if _vectorstore is None:
        index_path = settings.faiss_index_path
        if os.path.exists(index_path):
            _vectorstore = FAISS.load_local(
                index_path,
                _get_embeddings(),
                allow_dangerous_deserialization=True,
            )
    return _vectorstore


def _save_vectorstore() -> None:
    if _vectorstore is not None:
        _vectorstore.save_local(settings.faiss_index_path)


def _chunk_documents(docs: list[Document]) -> list[Document]:
    """Split documents into overlapping chunks for embedding."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(docs)


# ── Public API ─────────────────────────────────────────────────────────────


async def ingest_pdf(file_path: str, source_name: str) -> dict:
    """Load a PDF, chunk it, embed it, add to FAISS index."""
    global _vectorstore

    loader = PyPDFLoader(file_path)
    raw_docs = loader.load()

    # Tag with source metadata
    for doc in raw_docs:
        doc.metadata["source"] = source_name

    chunks = _chunk_documents(raw_docs)

    embeddings = _get_embeddings()
    if _vectorstore is None:
        _vectorstore = FAISS.from_documents(chunks, embeddings)
    else:
        _vectorstore.add_documents(chunks)

    _save_vectorstore()

    return {
        "source": source_name,
        "pages": len(raw_docs),
        "chunks": len(chunks),
    }


async def ingest_url(url: str) -> dict:
    """Scrape a URL, chunk, embed, add to FAISS index."""
    global _vectorstore

    loader = WebBaseLoader(url)
    raw_docs = loader.load()

    for doc in raw_docs:
        doc.metadata["source"] = url

    chunks = _chunk_documents(raw_docs)

    embeddings = _get_embeddings()
    if _vectorstore is None:
        _vectorstore = FAISS.from_documents(chunks, embeddings)
    else:
        _vectorstore.add_documents(chunks)

    _save_vectorstore()

    return {
        "source": url,
        "chunks": len(chunks),
    }


async def retrieve_context(query: str, k: int = 4) -> list[dict]:
    """
    Semantic similarity search against FAISS index.
    Returns top-k chunks with source metadata and relevance score.
    """
    vs = _get_vectorstore()
    if vs is None:
        return []

    results = vs.similarity_search_with_score(query, k=k)

    return [
        {
            "content": doc.page_content,
            "source": doc.metadata.get("source", "unknown"),
            "page": doc.metadata.get("page", None),
            "score": float(score),
        }
        for doc, score in results
    ]


async def rag_query(query: str, session_id: str) -> dict:
    """
    Full RAG pipeline:
    1. Retrieve relevant context from FAISS
    2. Build augmented prompt
    3. Query LLM with context + conversation history
    """
    from langchain.chains import ConversationalRetrievalChain
    from services.memory_service import get_or_create_memory

    vs = _get_vectorstore()
    if vs is None:
        return {
            "answer": "No documents have been ingested yet. Please upload a PDF or URL first.",
            "sources": [],
        }

    if settings.llm_provider.lower() == "ollama":
        llm = ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=settings.temperature,
        )
    else:
        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(
            model=settings.openai_model,
            openai_api_key=settings.openai_api_key,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
        )

    memory = get_or_create_memory(session_id)

    chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vs.as_retriever(search_kwargs={"k": 4}),
        memory=memory,
        return_source_documents=True,
        verbose=False,
    )

    result = chain.invoke({"question": query})

    sources = list({
        doc.metadata.get("source", "unknown")
        for doc in result.get("source_documents", [])
    })

    return {
        "answer": result["answer"],
        "sources": sources,
    }
