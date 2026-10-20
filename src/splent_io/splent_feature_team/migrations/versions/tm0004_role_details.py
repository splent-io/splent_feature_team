"""Optional description, logo and website for team roles.

A product that groups its people by organisation shows each group with a
description and a logo. The three columns are nullable, so every existing
role keeps rendering as the plain heading it was.

Revision ID: tm0004_role_details
Revises: tm0003_roles_m2m
"""

import sqlalchemy as sa
from alembic import op

revision = "tm0004_role_details"
down_revision = "tm0003_roles_m2m"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("role", sa.Column("description", sa.Text(), nullable=True))
    op.add_column("role", sa.Column("logo", sa.String(length=512), nullable=True))
    op.add_column("role", sa.Column("link", sa.String(length=512), nullable=True))


def downgrade():
    op.drop_column("role", "link")
    op.drop_column("role", "logo")
    op.drop_column("role", "description")
