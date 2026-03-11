from typing import List, Tuple

import numpy as np
import psycopg2
from pgvector.psycopg2 import register_vector

from config import DB_CONFIG


class VectorStore:
    """
    Accès en lecture à la table documents (PostgreSQL + pgvector)
    pour récupérer les chunks les plus pertinents d'un document.
    """

    def __init__(self) -> None:
        self._conn = psycopg2.connect(**DB_CONFIG)
        register_vector(self._conn)

    def close(self) -> None:
        if self._conn:
            self._conn.close()

    def get_top_chunks(
        self,
        project_id: str,
        doc_id: str,
        query_embedding: np.ndarray,
        top_k: int = 20,
    ) -> List[Tuple[str, dict]]:
        """
        Retourne les chunks les plus proches pour un (project_id, doc_id) donné.
        """
        with self._conn.cursor() as cur:
            cur.execute(
                """
                SELECT content, metadata
                FROM documents
                WHERE project_id = %s
                  AND doc_id     = %s
                ORDER BY embedding <-> %s::vector
                LIMIT %s
                """,
                (project_id, doc_id, query_embedding.tolist(), top_k),
            )
            rows = cur.fetchall()

        results: List[Tuple[str, dict]] = []
        for content, metadata in rows:
            results.append((content, metadata or {}))
        return results

