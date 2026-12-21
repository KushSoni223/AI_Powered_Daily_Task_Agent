
from app.services.project_document_service import (
    ProjectDocumentService,
)


def test_document_processing():

    filename = "sample_project.txt"

    content = b"""
    AI Powered Daily Task Agent

    This project helps developers manage daily tasks.

    It provides task creation, task prioritization,
    deadline tracking, productivity analytics,
    AI task recommendations and daily planning.

    The backend uses FastAPI and PostgreSQL.
    Gemini provides AI-powered capabilities.
    """

    result = ProjectDocumentService.process_document(
        filename,
        content
    )

    print("\nDOCUMENT PROCESSING RESULT")
    print("--------------------------")

    print("Document ID:", result.document_id)
    print("Filename:", result.filename)
    print("Total chunks:", result.total_chunks)
    print("Message:", result.message)

    assert result.document_id
    assert result.filename == filename
    assert result.total_chunks > 0


if __name__ == "__main__":
    test_document_processing()
