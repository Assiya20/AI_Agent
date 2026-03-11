import asyncio

from schemas import ReportRequest
from service import generate_report


async def main() -> None:
    # À adapter selon tes IDs réels en base
    req = ReportRequest(
        project_id="project-123",
        doc_id="doc-456",
        report_title="Rapport de conformité (test local)",
        objective="Résumer les obligations principales pour la direction.",
        output_language="fr",
        tone="formel",
        max_sections=5,
        extra_instructions="Mettre l'accent sur les articles de confidentialité.",
    )

    report = await generate_report(req)

    print("=" * 80)
    print(f"Projet : {report.project_id} | Document : {report.doc_id}")
    print(f"Titre  : {report.report_title}")
    print("=" * 80)
    print(report.content)
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())

