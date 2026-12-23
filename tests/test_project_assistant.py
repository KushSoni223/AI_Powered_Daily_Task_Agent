
from app.schemas.project_assistant import ProjectAssistantRequest

from app.services.project_assistant_service import (
    ProjectAssistantService,
)


def test_project_assistant(project_document_index):

    request = ProjectAssistantRequest(
        question="Which technology is used for backend development?",
        top_k=3
    )

    result = ProjectAssistantService.answer_question(
        request
    )

    print("\nPROJECT ASSISTANT RESULT")
    print("------------------------")

    print("\nQuestion:")
    print(result.question)

    print("\nAI Answer:")
    print(result.answer)

    print("\nTotal Sources:", result.total_sources)

    print("\nSources:")

    for source in result.sources:

        print("\nFilename:", source.filename)
        print("Chunk ID:", source.chunk_id)
        print("Content:", source.content)

    assert result.question == request.question
    assert result.answer
    assert result.total_sources == len(result.sources)


if __name__ == "__main__":
    test_project_assistant()
