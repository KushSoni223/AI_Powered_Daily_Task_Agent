
from typing import Literal

from pydantic import BaseModel, Field


class AIChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(
        min_length=1,
        max_length=5000
    )


class AIChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=5000
    )

    conversation_history: list[AIChatMessage] = Field(
        default_factory=list,
        max_length=20
    )


class AIChatToolCall(BaseModel):
    tool_name: str
    status: Literal["success", "failed"]
    result_summary: str


class AIChatResponse(BaseModel):
    answer: str

    tool_calls: list[AIChatToolCall] = Field(
        default_factory=list
    )
