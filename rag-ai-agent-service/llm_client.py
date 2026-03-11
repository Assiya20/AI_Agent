from typing import List

import httpx

from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from schemas import ReportRequest


def build_system_prompt() -> str:
    return (
        "Tu es un assistant expert en analyse de documents administratifs et d'appels d'offres en français. "
        "Tu DOIS toujours répondre en français, dans un style clair, professionnel et structuré. "
        "Tu dois t'appuyer strictement sur le contexte fourni (ne jamais inventer d'informations). "
        "Le rapport doit être organisé avec une introduction, des sections thématiques et une conclusion, "
        "et rester fidèle à l'objectif indiqué par l'utilisateur."
    )


def build_user_prompt(req: ReportRequest, context_chunks: List[str]) -> str:
    context_text = "\n\n---\n\n".join(context_chunks)
    title = req.report_title or "Rapport sur le document fourni"

    instructions = [
        f"Titre du rapport : {title}",
        f"Objectif : {req.objective}",
        f"Langue de sortie : {req.output_language}",
        f"Ton : {req.tone}",
        f"Nombre maximum de sections : {req.max_sections}",
    ]
    if req.extra_instructions:
        instructions.append(f"Instructions supplémentaires : {req.extra_instructions}")

    instruction_block = "\n".join(instructions)

    return (
        f"{instruction_block}\n\n"
        f"Contexte extrait du document (ne pas inventer d'informations non présentes) :\n"
        f"{context_text}\n\n"
        "Génère un rapport structuré avec introduction, sections et conclusion."
    )


async def call_ollama(req: ReportRequest, context_chunks: List[str]) -> str:
    """
    Appelle le modèle Ollama avec un prompt construit à partir de la requête
    et des chunks de contexte.
    """
    system_prompt = build_system_prompt()
    user_prompt = build_user_prompt(req, context_chunks)

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=300.0) as client:
        try:
            resp = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:  # type: ignore[name-defined]
            text = exc.response.text if exc.response is not None else ""
            raise RuntimeError(f"Ollama HTTP {exc.response.status_code}: {text}") from exc
        except httpx.RequestError as exc:  # type: ignore[name-defined]
            raise RuntimeError(f"Erreur réseau vers Ollama: {exc}") from exc

        try:
            data = resp.json()
        except ValueError as exc:
            raise RuntimeError(f"Réponse Ollama non valide (JSON): {resp.text[:500]}") from exc

    message = data.get("message", {})
    content = message.get("content", "")
    return content.strip()

