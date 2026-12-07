
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class LearningTask(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    completed: bool = False


class LearningMilestone(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    due_date: date | None = None
    completed: bool = False


class LearningActivityCreate(BaseModel):
    career_goal_id: int = Field(gt=0)
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5)
    skill: str | None = Field(default=None, max_length=150)
    tasks: list[LearningTask] = Field(default_factory=list)
    target_date: date | None = None
    milestones: list[LearningMilestone] = Field(default_factory=list)


class LearningActivityUpdate(BaseModel):
    status: Literal["pending", "in_progress", "completed"] | None = None
    evidence: str | None = None
    tasks: list[LearningTask] | None = None
    target_date: date | None = None
    milestones: list[LearningMilestone] | None = None


class LearningActivityResponse(BaseModel):
    id: int
    career_goal_id: int | None = None
    title: str
    description: str
    skill: str | None = None
    tasks: list[LearningTask] = Field(default_factory=list)
    target_date: date | None = None
    milestones: list[LearningMilestone] = Field(default_factory=list)
    status: str
    evidence: str | None = None
    created_at: datetime
    updated_at: datetime | None = None
    completed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
