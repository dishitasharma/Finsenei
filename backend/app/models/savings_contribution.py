
from sqlalchemy import (
    Column,
    Integer,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
    String,
    func,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class SavingsContribution(Base):
    __tablename__ = "savings_contributions"

    id = Column(Integer, primary_key=True, index=True)

    goal_id = Column(
        Integer,
        ForeignKey("savings_goals.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    amount = Column(
        Numeric(14, 2),
        nullable=False
    )

    note = Column(String(255), nullable=True)

    contributed_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_savings_contributions_amount_positive"
        ),
    )

    goal = relationship(
        "SavingsGoal",
        back_populates="contributions"
    )
