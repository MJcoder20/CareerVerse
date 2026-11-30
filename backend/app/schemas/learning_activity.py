from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class LearningActivityCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5)
    skill: str | None = Field(default=None, max_length=150)


class LearningActivityUpdate(BaseModel):
    status: Literal["pending", "in_progress", "completed"] | None = None
    evidence: str | None = None


class LearningActivityResponse(BaseModel):
    id: int
    career_goal_id: int | None = None
    title: str
    description: str
    skill: str | None = None
    status: str
    evidence: str | None = None
    created_at: datetime
    updated_at: datetime | None = None
    completed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)