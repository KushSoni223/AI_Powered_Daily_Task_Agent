
import os
import pytest

from app.services.ai_service import AIService


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("GEMINI_API_KEY"),
    reason="Gemini API key is not configured."
)
def test_gemini_connection():

    prompt = """
    You are an AI assistant.

    Explain in two sentences why task prioritization
    is important for software developers.
    """

    response = AIService.generate_response(prompt)

    assert response is not None
    assert isinstance(response, str)
    assert len(response.strip()) > 0
