
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.transaction import Transaction


class Category(Base):
    __tablename__ = "categories"

    __table_args__ = (
        CheckConstraint(
            "type IN ('income', 'expense')",
            name="check_category_type"
        ),
        Index(
            "uq_default_category_name_type",
            "name",
            "type",
            unique=True,
            postgresql_where=text("user_id IS NULL")
        ),
        Index(
            "uq_custom_category_name_type_user",
            "name",
            "type",
            "user_id",
            unique=True,
            postgresql_where=text("user_id IS NOT NULL")
        )
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )

    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="category"
    )
