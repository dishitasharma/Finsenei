
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    Date,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class SavingsGoal(Base):
    __tablename__ = "savings_goals"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    name = Column(String(150), nullable=False)

    description = Column(String(500), nullable=True)

    target_amount = Column(
        Numeric(14, 2),
        nullable=False
    )

    current_amount = Column(
        Numeric(14, 2),
        nullable=False,
        default=0
    )

    target_date = Column(Date, nullable=True)

    status = Column(
        String(20),
        nullable=False,
        default="active"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "target_amount > 0",
            name="ck_savings_goals_target_positive"
        ),
        CheckConstraint(
            "current_amount >= 0",
            name="ck_savings_goals_current_nonnegative"
        ),
        CheckConstraint(
            "current_amount <= target_amount",
            name="ck_savings_goals_current_lte_target"
        ),
        CheckConstraint(
            "status IN ('active', 'completed', 'cancelled')",
            name="ck_savings_goals_valid_status"
        ),
    )

    user = relationship("User")

    contributions = relationship(
        "SavingsContribution",
    	back_populates="goal",
    	cascade="all, delete-orphan",
    	order_by="SavingsContribution.contributed_at.desc()"
    )