
import os

from google import genai
from google.genai import types
from sqlalchemy.orm import Session

from app.schemas.ai_chat import (
    AIChatRequest,
    AIChatResponse,
    AIChatToolCall,
)
from app.services.ai_service import AIService
from app.services.task_agent_tools import TaskAgentTools


class AITaskAgentService:

    MAX_TOOL_ROUNDS = 3

    @staticmethod
    def _create_tools():

        get_tasks = types.FunctionDeclaration(
            name="get_tasks",
            description="Retrieve tasks, optionally filtered by status.",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "status": {
                        "type": "STRING",
                        "description": (
                            "Optional task status: pending, "
                            "in_progress, completed, or blocked."
                        )
                    },
                    "limit": {
                        "type": "INTEGER",
                        "description": "Maximum number of tasks, between 1 and 50."
                    }
                }
            }
        )

        get_overdue_tasks = types.FunctionDeclaration(
            name="get_overdue_tasks",
            description="Retrieve all overdue tasks.",
            parameters={
                "type": "OBJECT",
                "properties": {}
            }
        )

        get_task_details = types.FunctionDeclaration(
            name="get_task_details",
            description="Retrieve details of a task using its task ID.",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "task_id": {
                        "type": "INTEGER",
                        "description": "The ID of the task."
                    }
                },
                "required": ["task_id"]
            }
        )

        return [
            types.Tool(
                function_declarations=[
                    get_tasks,
                    get_overdue_tasks,
                    get_task_details
                ]
            )
        ]

    @staticmethod
    def _execute_tool(
        db: Session,
        user_id: int,
        tool_name: str,
        arguments: dict
    ):

        if tool_name == "get_tasks":
            return TaskAgentTools.get_tasks(
                db=db,
                status=arguments.get("status"),
                limit=arguments.get("limit", 20),
                user_id=user_id
            )

        if tool_name == "get_overdue_tasks":
            return TaskAgentTools.get_overdue_tasks(db=db, user_id=user_id)

        if tool_name == "get_task_details":
            return TaskAgentTools.get_task_details(
                db=db,
                task_id=arguments["task_id"],
                user_id=user_id
            )

        raise ValueError("Unsupported AI tool.")

    @staticmethod
    def chat(
        db: Session,
        request: AIChatRequest,
        user_id: int = 1
    ) -> AIChatResponse:

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            message = request.message.lower()
            if "overdue" in message:
                result = TaskAgentTools.get_overdue_tasks(db=db, user_id=user_id)
                summary = f"Found {len(result)} overdue task(s)."
            elif "pending" in message:
                result = TaskAgentTools.get_tasks(db=db, user_id=user_id, status="pending")
                summary = f"Found {len(result)} pending task(s)."
            elif "blocked" in message:
                result = TaskAgentTools.get_tasks(db=db, user_id=user_id, status="blocked")
                summary = f"Found {len(result)} blocked task(s)."
            else:
                result = TaskAgentTools.get_tasks(db=db, user_id=user_id)
                summary = f"Found {len(result)} task(s) in your workspace."

            if result:
                summary += " " + ", ".join(str(item["title"]) for item in result[:10])

            return AIChatResponse(answer=summary, tool_calls=[
                AIChatToolCall(
                    tool_name="get_tasks",
                    status="success",
                    result_summary=summary,
                )
            ])

        client = genai.Client(api_key=api_key)

        contents = []

        for message in request.conversation_history:
            contents.append(
                types.Content(
                    role=(
                        "user"
                        if message.role == "user"
                        else "model"
                    ),
                    parts=[
                        types.Part.from_text(text=message.content)
                    ]
                )
            )

        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=request.message)
                ]
            )
        )

        system_instruction = """
        You are an AI assistant for a task management application.

        Your responsibilities:
        - Answer questions about tasks.
        - Retrieve real task information using the available tools.
        - Explain task status, priorities and deadlines.
        - Never invent task records or database information.
        - If a task does not exist, clearly say so.
        - Use tools whenever the user asks for actual task information.
        - Do not claim that an action was performed unless a tool confirms it.
        - You are currently a read-only assistant.
        - Never create, update or delete tasks.
        - Keep answers clear and practical.
        """

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=AITaskAgentService._create_tools(),
            temperature=0.2
        )

        tool_calls = []

        for _ in range(AITaskAgentService.MAX_TOOL_ROUNDS):

            response = client.models.generate_content(
                model=AIService.MODEL_NAME,
                contents=contents,
                config=config
            )

            function_calls = response.function_calls

            if not function_calls:
                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                return AIChatResponse(
                    answer=response.text,
                    tool_calls=tool_calls
                )

            model_content = response.candidates[0].content
            contents.append(model_content)

            function_response_parts = []

            for function_call in function_calls:

                tool_name = function_call.name
                arguments = dict(function_call.args or {})

                try:
                    result = AITaskAgentService._execute_tool(
                        db=db,
                        tool_name=tool_name,
                        arguments=arguments,
                        user_id=user_id
                    )

                    tool_calls.append(
                        AIChatToolCall(
                            tool_name=tool_name,
                            status="success",
                            result_summary="Tool executed successfully."
                        )
                    )

                    function_result = {
                        "result": result
                    }

                except Exception as exc:

                    tool_calls.append(
                        AIChatToolCall(
                            tool_name=tool_name,
                            status="failed",
                            result_summary=str(exc)
                        )
                    )

                    function_result = {
                        "error": str(exc)
                    }

                function_response_parts.append(
                    types.Part.from_function_response(
                        name=tool_name,
                        response=function_result
                    )
                )

            contents.append(
                types.Content(
                    role="user",
                    parts=function_response_parts
                )
            )

        return AIChatResponse(
            answer=(
                "I reached the maximum number of tool operations "
                "for this request. Please try a more specific question."
            ),
            tool_calls=tool_calls
        )
