
from app.database.database import SessionLocal
from app.schemas.ai_chat import AIChatRequest, AIChatMessage
from app.services.ai_task_agent_service import AITaskAgentService


def test_ai_task_agent():

    db = SessionLocal()

    try:
        request = AIChatRequest(
            message="Show me all my pending tasks.",
            conversation_history=[]
        )

        response = AITaskAgentService.chat(
            db=db,
            request=request
        )

        print("\n--- AI AGENT RESPONSE ---")
        print(response.answer)

        print("\n--- TOOL CALLS ---")

        for tool in response.tool_calls:
            print(
                f"Tool: {tool.tool_name}, "
                f"Status: {tool.status}, "
                f"Result: {tool.result_summary}"
            )

        assert response.answer
        assert any(
            tool.tool_name == "get_tasks"
            and tool.status == "success"
            for tool in response.tool_calls
        )

    finally:
        db.close()


if __name__ == "__main__":
    test_ai_task_agent()
