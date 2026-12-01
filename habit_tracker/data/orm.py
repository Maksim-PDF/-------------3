from datetime import datetime

from sqlalchemy import (
    Column, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class HabitORM(Base):
    __tablename__ = "habits"

    id = Column(String(32), primary_key=True)
    name = Column(String(60), nullable=False, unique=True)
    target_per_week = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    completions = relationship(
        "CompletionORM",
        back_populates="habit",
        cascade="all, delete-orphan",
        order_by="CompletionORM.day",
    )


class CompletionORM(Base):
    __tablename__ = "completions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    habit_id = Column(String(32), ForeignKey("habits.id", ondelete="CASCADE"), nullable=False)
    day = Column(Date, nullable=False)

    habit = relationship("HabitORM", back_populates="completions")

    __table_args__ = (UniqueConstraint("habit_id", "day", name="uq_habit_day"),)