
import os

from google import genai


class AIService:

    MODEL_NAME = "gemini-3.5-flash-lite"

    @staticmethod
    def generate_response(prompt: str) -> str:

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY is missing from environment variables"
            )

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=AIService.MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response"
            )

        return response.text
