from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)

from app.core.database import Base


class CareerGoal(Base):
    __tablename__ = "career_goals"

    __table_args__ = (
        CheckConstraint(
            "target_simulations >= 1",
            name="ck_career_goal_target_simulations_positive",
        ),
        CheckConstraint(
            "target_xp >= 100",
            name="ck_career_goal_target_xp_positive",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    career_role = Column(String(150), nullable=False)

    target_simulations = Column(
        Integer,
        default=5,
        nullable=False,
    )

    target_xp = Column(
        Integer,
        default=1000,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )