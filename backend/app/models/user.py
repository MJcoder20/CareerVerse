from sqlalchemy import Boolean, Column, DateTime, Integer, String, func
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    supabase_uid = Column(String(36), unique=True, nullable=True, index=True)

    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(150), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Supabase manages passwords; retain nullable field for legacy compatibility.
    hashed_password = Column(String(255), nullable=True)

    # Persistent gamification
    total_xp = Column(Integer, default=0, nullable=False)