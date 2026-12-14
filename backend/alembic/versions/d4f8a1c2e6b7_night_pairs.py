"""[2026-12-14] 夜班固定搭档表

Revision ID: d4f8a1c2e6b7
Revises: b1f7c2a90d31
"""
from alembic import op

revision = "d4f8a1c2e6b7"
down_revision = "b1f7c2a90d31"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 用 IF NOT EXISTS，保证对"已手工建过表"的环境也幂等
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS night_pairs (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id),
            employee_a_id UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
            employee_b_id UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
            note TEXT,
            active BOOLEAN NOT NULL DEFAULT TRUE,
            CONSTRAINT uq_night_pair UNIQUE (team_id, employee_a_id, employee_b_id)
        )
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS night_pairs")
