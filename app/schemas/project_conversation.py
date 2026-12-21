
from datetime import datetime

from pydantic import BaseModel, Field


class ProjectConversationCreate(BaseModel):

    project_id: int = Field(gt=0)

    title: str = Field(
        default="New Conversation",
        min_length=1,
        max_length=200
    )


class ProjectConversationResponse(BaseModel):

    id: int
    project_id: int
    title: str
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectConversationMessageResponse(BaseModel):

    id: int
    conversation_id: int
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectConversationHistoryResponse(BaseModel):

    conversation_id: int
    project_id: int
    total_messages: int
    messages: list[ProjectConversationMessageResponse]
