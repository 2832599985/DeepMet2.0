"""Initial migration - create metabolites table

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'metabolites',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('metabolite_id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=500), nullable=False),
        sa.Column('smiles', sa.Text(), nullable=True),
        sa.Column('formula', sa.String(length=100), nullable=True),
        sa.Column('exact_mass', sa.Float(), nullable=True),
        sa.Column('frequency', sa.Integer(), nullable=True),
        sa.Column('hmdb_id', sa.String(length=20), nullable=True),
        sa.Column('status', sa.Enum('QUANTIFIED', 'DETECTED', 'EXPECTED', name='metabolitestatus'), nullable=True),
        sa.Column('superclass', sa.String(length=200), nullable=True),
        sa.Column('class_name', sa.String(length=200), nullable=True),
        sa.Column('subclass', sa.String(length=200), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_metabolites_classification', 'metabolites', ['superclass', 'class_name', 'subclass'], unique=False)
    op.create_index('ix_metabolites_mass_search', 'metabolites', ['exact_mass'], unique=False)
    op.create_index(op.f('ix_metabolites_class_name'), 'metabolites', ['class_name'], unique=False)
    op.create_index(op.f('ix_metabolites_exact_mass'), 'metabolites', ['exact_mass'], unique=False)
    op.create_index(op.f('ix_metabolites_formula'), 'metabolites', ['formula'], unique=False)
    op.create_index(op.f('ix_metabolites_hmdb_id'), 'metabolites', ['hmdb_id'], unique=False)
    op.create_index(op.f('ix_metabolites_metabolite_id'), 'metabolites', ['metabolite_id'], unique=True)
    op.create_index(op.f('ix_metabolites_name'), 'metabolites', ['name'], unique=False)
    op.create_index(op.f('ix_metabolites_subclass'), 'metabolites', ['subclass'], unique=False)
    op.create_index(op.f('ix_metabolites_superclass'), 'metabolites', ['superclass'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_metabolites_superclass'), table_name='metabolites')
    op.drop_index(op.f('ix_metabolites_subclass'), table_name='metabolites')
    op.drop_index(op.f('ix_metabolites_name'), table_name='metabolites')
    op.drop_index(op.f('ix_metabolites_metabolite_id'), table_name='metabolites')
    op.drop_index(op.f('ix_metabolites_hmdb_id'), table_name='metabolites')
    op.drop_index(op.f('ix_metabolites_formula'), table_name='metabolites')
    op.drop_index(op.f('ix_metabolites_exact_mass'), table_name='metabolites')
    op.drop_index(op.f('ix_metabolites_class_name'), table_name='metabolites')
    op.drop_index('ix_metabolites_mass_search', table_name='metabolites')
    op.drop_index('ix_metabolites_classification', table_name='metabolites')
    op.drop_table('metabolites')
    op.execute('DROP TYPE IF EXISTS metabolitestatus')
