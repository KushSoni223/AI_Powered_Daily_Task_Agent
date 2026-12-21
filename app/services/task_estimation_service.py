
import json
import re

from app.schemas.task_estimation import (
    TaskEstimationRequest,
    TaskEstimationResponse,
)
from app.services.ai_service import AIService


class TaskEstimationService:

    @staticmethod
    def estimate_task(
        request: TaskEstimationRequest
    ) -> TaskEstimationResponse:

        prompt = f"""
You are an experienced software engineering project estimator.

Analyze the following development task and estimate its effort.

TASK INFORMATION:

Title: {request.title}

Description: {request.description}

Developer Experience Level: {request.experience_level}

ESTIMATION GUIDELINES:

1. Estimate realistic development effort in hours.
2. Consider implementation, debugging, and basic testing.
3. Do not assume that all external dependencies are already available.
4. Consider the developer's experience level.
5. Identify important assumptions.
6. Break the task into practical development activities.
7. Do not underestimate complex integrations.
8. Provide a difficulty score between 1 and 10.
9. Provide an honest confidence level.
10. Return only valid JSON. Do not use Markdown code fences.

Return JSON using exactly this structure:

{{
    "estimated_hours": 6.0,
    "complexity": "high",
    "difficulty_score": 8,
    "reasoning": "Explanation of the estimate.",
    "assumptions": [
        "Required project setup is already available."
    ],
    "suggested_activities": [
        "Analyze requirements",
        "Implement functionality",
        "Perform testing"
    ],
    "estimation_confidence": "medium"
}}

Allowed complexity values:
low, medium, high, very_high

Allowed confidence values:
low, medium, high

Difficulty score must be between 1 and 10.
Estimated hours must be greater than 0 and at most 1000.
"""

        try:
            ai_response = AIService.generate_response(prompt)
        except ValueError:
            text = f"{request.title} {request.description}".lower()
            complexity = "low"
            difficulty = 3
            estimated_hours = 2.0
            if any(word in text for word in ("api", "database", "auth", "integration", "deploy")):
                complexity = "high"
                difficulty = 7
                estimated_hours = 6.0
            elif any(word in text for word in ("frontend", "form", "dashboard", "page")):
                complexity = "medium"
                difficulty = 5
                estimated_hours = 4.0

            if request.experience_level == "beginner":
                estimated_hours *= 1.25
                difficulty = min(10, difficulty + 1)
            elif request.experience_level == "advanced":
                estimated_hours *= 0.85

            return TaskEstimationResponse(
                estimated_hours=round(estimated_hours, 1),
                complexity=complexity,
                difficulty_score=difficulty,
                reasoning="Rule-based estimate used because the AI provider is not configured.",
                assumptions=["Required project setup and dependencies are available."],
                suggested_activities=["Analyze requirements", "Implement functionality", "Test the implementation"],
                estimation_confidence="medium",
            )

        try:
            cleaned_response = re.sub(
                r"^```(?:json)?\s*|\s*```$",
                "",
                ai_response.strip(),
                flags=re.IGNORECASE
            )

            ai_result = json.loads(cleaned_response)

            result = TaskEstimationResponse.model_validate(
                ai_result
            )

            return result

        except (json.JSONDecodeError, ValueError) as exc:
            raise ValueError(
                "AI returned an invalid task estimation response."
            ) from exc
