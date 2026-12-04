
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '083ba0f6c76a'
down_revision: Union[str, Sequence[str], None] = '91dc76a4173e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add ownership support for custom categories.
    op.add_column(
        'categories',
        sa.Column('user_id', sa.Integer(), nullable=True)
    )

    # Remove the previous global category-name constraint.
    op.drop_constraint(
        'categories_name_key',
        'categories',
        type_='unique'
    )

    # Add indexes.
    op.create_index(
        'ix_categories_user_id',
        'categories',
        ['user_id'],
        unique=False
    )

    op.create_index(
        'uq_custom_category_name_type_user',
        'categories',
        ['name', 'type', 'user_id'],
        unique=True,
        postgresql_where=sa.text('user_id IS NOT NULL')
    )

    op.create_index(
        'uq_default_category_name_type',
        'categories',
        ['name', 'type'],
        unique=True,
        postgresql_where=sa.text('user_id IS NULL')
    )

    # Add named ownership foreign key.
    op.create_foreign_key(
        'fk_categories_user_id_users',
        'categories',
        'users',
        ['user_id'],
        ['id'],
        ondelete='CASCADE'
    )

    # Update transaction category deletion behavior.
    op.drop_constraint(
        'transactions_category_id_fkey',
        'transactions',
        type_='foreignkey'
    )

    op.create_foreign_key(
        'fk_transactions_category_id_categories',
        'transactions',
        'categories',
        ['category_id'],
        ['id'],
        ondelete='SET NULL'
    )


def downgrade() -> None:
    # Restore original transaction category foreign key.
    op.drop_constraint(
        'fk_transactions_category_id_categories',
        'transactions',
        type_='foreignkey'
    )

    op.create_foreign_key(
        'transactions_category_id_fkey',
        'transactions',
        'categories',
        ['category_id'],
        ['id']
    )

    # Remove category ownership foreign key.
    op.drop_constraint(
        'fk_categories_user_id_users',
        'categories',
        type_='foreignkey'
    )

    # Remove new indexes.
    op.drop_index(
        'uq_default_category_name_type',
        table_name='categories'
    )

    op.drop_index(
        'uq_custom_category_name_type_user',
        table_name='categories'
    )

    op.drop_index(
        'ix_categories_user_id',
        table_name='categories'
    )

    # Restore the original unique constraint.
    op.create_unique_constraint(
        'categories_name_key',
        'categories',
        ['name']
    )

    op.drop_column('categories', 'user_id')
