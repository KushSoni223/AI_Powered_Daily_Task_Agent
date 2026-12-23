
import pytest

from app.database.init_db import init_db


init_db()


@pytest.fixture(scope="session")
def project_document_index(tmp_path_factory):
    from app.services.project_document_service import (
        ProjectDocumentService,
    )

    service = ProjectDocumentService

    # Create isolated test storage.
    test_storage = tmp_path_factory.mktemp("project_documents")
    test_chroma = tmp_path_factory.mktemp("project_chroma")

    # Redirect storage away from the real application data.
    service.STORAGE_DIR = test_storage
    service.CHROMA_DIR = test_chroma
    service._collection = None

    filename = "ci_sample_project.txt"

    content = b"""
    AI Powered Daily Task Agent

    This project helps developers manage daily tasks.

    It provides task creation, task prioritization,
    deadline tracking, productivity analytics,
    AI task recommendations and daily planning.

    The backend uses FastAPI and PostgreSQL.
    Gemini provides AI-powered capabilities.
    """

    result = service.process_document(
        filename=filename,
        file_content=content,
        project_id=1,
    )

    assert result.document_id
    assert result.total_chunks > 0

    return result
