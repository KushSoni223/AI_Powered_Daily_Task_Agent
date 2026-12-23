
from app.services.project_assistant_service import (
    ProjectAssistantService,
)


def test_semantic_search(project_document_index):

    question = (
        "Which technology is used for backend development?"
    )

    results = ProjectAssistantService.retrieve_relevant_chunks(
        question=question,
        top_k=3
    )

    print("\nSEMANTIC SEARCH RESULTS")
    print("-----------------------")

    print("Question:", question)

    print("Total results:", len(results))

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")

        print("Filename:", result["filename"])
        print("Chunk ID:", result["chunk_id"])
        print("Distance:", result["distance"])
        print("Content:", result["content"])

    assert len(results) > 0

    assert all(
        "content" in result
        for result in results
    )


if __name__ == "__main__":
    test_semantic_search()
