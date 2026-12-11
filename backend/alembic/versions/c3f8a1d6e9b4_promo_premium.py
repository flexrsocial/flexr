"""promo_premium

Revision ID: c3f8a1d6e9b4
Revises: f1a7c3e9b5d2
Create Date: 2026-12-11 23:00:00.000000

Aktion "3 Monate Premium nach bestandener Prüfung, erste 100 Konten"
(app/promo.py): Spalte users.promo_premium_until und Nachweistabelle
promo_grants. Keine Datenkorrektur - beschenkt werden nur Konten, die ab dem
Deploy freigeschaltet werden.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = 'c3f8a1d6e9b4'
down_revision: Union[str, None] = 'f1a7c3e9b5d2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('promo_premium_until', sa.DateTime(), nullable=True))
    op.create_table(
        'promo_grants',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('user_id', sa.String(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('campaign', sa.String(length=40), nullable=False),
        sa.Column('granted_at', sa.DateTime(), nullable=False),
        sa.Column('premium_until', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_promo_grants_user_id', 'promo_grants', ['user_id'])
    op.create_index('ix_promo_grants_campaign', 'promo_grants', ['campaign'])


def downgrade() -> None:
    op.drop_index('ix_promo_grants_campaign', table_name='promo_grants')
    op.drop_index('ix_promo_grants_user_id', table_name='promo_grants')
    op.drop_table('promo_grants')
    op.drop_column('users', 'promo_premium_until')
