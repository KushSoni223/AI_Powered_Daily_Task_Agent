
from app.services.ai_service import AIService


def test_gemini_connection():

    prompt = """
    You are an AI assistant.

    Explain in two sentences why task prioritization
    is important for software developers.
    """

    response = AIService.generate_response(prompt)

    print("\nGemini Response:")
    print(response)

    assert isinstance(response, str)
    assert len(response) > 0


if __name__ == "__main__":
    test_gemini_connection()
