
from datetime import datetime, date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ProjectStatus = Literal["active", "completed", "archived"]


class ProjectCreate(BaseModel):

    title: str = Field(
        min_length=3,
        max_length=200
    )

    description: str | None = None

    status: ProjectStatus = "active"

    start_date: date | None = None

    due_date: date | None = None


class ProjectUpdate(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200
    )

    description: str | None = None

    status: ProjectStatus | None = None

    start_date: date | None = None

    due_date: date | None = None


class ProjectResponse(BaseModel):

    id: int

    user_id: int

    title: str

    description: str | None

    status: str

    start_date: date | None

    due_date: date | None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
