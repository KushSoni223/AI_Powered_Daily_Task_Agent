
from datetime import date
from pydantic import BaseModel, Field, model_validator


class ProductivityInsightsRequest(BaseModel):

    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.start_date > self.end_date:
            raise ValueError(
                "Start date cannot be after end date."
            )

        return self


class ProductivityMetric(BaseModel):

    metric_name: str
    metric_value: float
    description: str


class ProductivityRecommendation(BaseModel):

    title: str
    description: str
    expected_benefit: str
    action: str


class ProductivityInsightsResponse(BaseModel):

    start_date: date
    end_date: date

    total_tasks: int
    completed_tasks: int
    pending_tasks: int

    total_hours_logged: float
    average_hours_per_task: float

    completion_rate: float = Field(ge=0, le=100)

    summary: str

    metrics: list[ProductivityMetric]

    recommendations: list[ProductivityRecommendation]
