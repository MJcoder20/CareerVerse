
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Date,
    ForeignKey,
    func,
    JSON,
)

from app.core.database import Base


class LearningActivity(Base):
    __tablename__ = "learning_activities"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    career_goal_id = Column(
        Integer,
        ForeignKey("career_goals.id"),
        nullable=True,
        index=True,
    )

    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)

    skill = Column(String(150), nullable=True)

    tasks = Column(
        JSON,
        nullable=False,
        default=list,
    )

    target_date = Column(
        Date,
        nullable=True,
    )

    milestones = Column(
        JSON,
        nullable=False,
        default=list,
    )

    status = Column(
        String(30),
        default="pending",
        nullable=False,
    )

    evidence = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )
