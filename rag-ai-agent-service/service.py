from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer

from config import EMBED_MODEL
from llm_client import call_ollama
from retrieval.vector_store import VectorStore
from schemas import ReportRequest, ReportResponse


_embedding_model: SentenceTransformer | None = None


def _get_embedding_model() -> SentenceTransformer:
    global _embedding_model  # noqa: PLW0603
    if _embedding_model is None:
        _embedding_model = SentenceTransformer(EMBED_MODEL, device="cpu")
    return _embedding_model


def _embed_query(text: str) -> np.ndarray:
    model = _get_embedding_model()
    if "e5" in EMBED_MODEL.lower():
        text = f"query: {text}"
    emb = model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
    return emb.astype(np.float32)


async def generate_report(req: ReportRequest) -> ReportResponse:
    """
    Service principal de génération de rapport.
    Conçu pour être appelé depuis un worker Kafka ou un script.
    """
    if not req.project_id.strip() or not req.doc_id.strip():
        raise ValueError("project_id et doc_id sont obligatoires.")

    # 1) Embedding de la requête / objectif
    query_embedding = _embed_query(req.objective)

    # 2) Récupération des meilleurs chunks pour ce document
    store = VectorStore()
    try:
        rows = store.get_top_chunks(req.project_id, req.doc_id, query_embedding, top_k=20)
    finally:
        store.close()

    if not rows:
        raise LookupError("Aucun contenu indexé trouvé pour ce project_id / doc_id.")

    context_chunks: List[str] = [content for content, _meta in rows]

    # 3) Appel du LLM (Ollama)
    content = await call_ollama(req, context_chunks)
    if not content:
        raise RuntimeError("LLM a retourné une réponse vide.")

    title = req.report_title or "Rapport généré sur le document"
    return ReportResponse(
        project_id=req.project_id,
        doc_id=req.doc_id,
        report_title=title,
        content=content,
    )

