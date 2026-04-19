"""Add test data

Revision ID: 002
Revises: 501858b3844f
Create Date: 2026-04-19 12:01:00

"""

from alembic import op
from sqlalchemy.sql import text

# revision identifiers, used by Alembic.
revision = "002"
down_revision = "501858b3844f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Добавляем тестового пользователя
    op.execute(
        text("""
        INSERT INTO users (email, hashed_password, full_name, is_admin)
        VALUES (
            'test@example.com',
            '$2b$12$nV25pvDUVLUvBZV2TrGjTO/S9NkybI2Ac9H2G.c7qTLBk7W3mO/tO',
            'Test User',
            false
        )
    """)
    )

    # Добавляем тестового администратора
    op.execute(
        text("""
        INSERT INTO users (email, hashed_password, full_name, is_admin)
        VALUES (
            'admin@example.com',
            '$2b$12$nV25pvDUVLUvBZV2TrGjTO/S9NkybI2Ac9H2G.c7qTLBk7W3mO/tO',
            'Admin User',
            true
        )
    """)
    )

    # Добавляем счет для тестового пользователя (user_id = 1)
    op.execute(
        text("""
        INSERT INTO accounts (user_id, balance)
        VALUES (1, 0.00)
    """)
    )


def downgrade() -> None:
    # Удаляем тестовые данные
    op.execute(text("DELETE FROM accounts WHERE user_id = 1"))
    op.execute(
        text(
            "DELETE FROM users WHERE email IN ('test@example.com', 'admin@example.com')"
        )
    )
