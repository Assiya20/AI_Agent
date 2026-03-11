from typing import Optional

from pydantic import BaseModel, Field


class ReportRequest(BaseModel):
    project_id: str = Field(..., min_length=1)
    doc_id: str = Field(..., min_length=1)
    report_title: Optional[str] = Field(
        None, description="Titre du rapport. Si absent, le modèle en proposera un."
    )
    objective: str = Field(
        ...,
        min_length=5,
        description="But du rapport (ex: résumé pour direction, analyse des risques...).",
    )
    output_language: str = Field(
        "fr",
        description="Langue de sortie du rapport (ex: fr, en).",
    )
    tone: str = Field(
        "formel",
        description="Ton du rapport (formel, exécutif, pédagogique...).",
    )
    max_sections: int = Field(
        5,
        ge=1,
        le=20,
        description="Nombre maximal de sections dans le rapport.",
    )
    extra_instructions: Optional[str] = Field(
        None,
        description="Instructions supplémentaires pour guider le LLM.",
    )


class ReportResponse(BaseModel):
    project_id: str
    doc_id: str
    report_title: str
    content: str

