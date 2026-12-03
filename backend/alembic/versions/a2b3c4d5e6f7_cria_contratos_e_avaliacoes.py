"""cria tabelas contratos e avaliacoes

Revision ID: a2b3c4d5e6f7
Revises: f19a4d3e2b10
Create Date: 2026-11-26 21:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = "a2b3c4d5e6f7"
down_revision = "f19a4d3e2b10"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "contratos",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("proposta_id", sa.Integer(), sa.ForeignKey("propostas.id"), nullable=False, unique=True),
        sa.Column("imovel_id", sa.Integer(), sa.ForeignKey("imoveis.id"), nullable=False),
        sa.Column("corretor_id", sa.Integer(), sa.ForeignKey("usuarios.id"), nullable=False),
        sa.Column("tipo", sa.String(length=20), nullable=False),
        sa.Column("valor_final", sa.Numeric(12, 2), nullable=False),
        sa.Column("data_inicio", sa.Date(), nullable=False),
        sa.Column("data_termino", sa.Date(), nullable=True),
        sa.Column("caminho_pdf", sa.String(length=500),
        sa.Column("status", sa.String(length=30), nullable=False, server_default="AGUARDANDO_ACEITE"),
        sa.Column("observacao_cliente", sa.String(length=500), nullable=True), nullable=False),
        sa.Column("registrado_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "avaliacoes",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("visita_id", sa.Integer(), sa.ForeignKey("solicitacoes_visita.id"), nullable=False, unique=True),
        sa.Column("cliente_id", sa.Integer(), sa.ForeignKey("usuarios.id"), nullable=False),
        sa.Column("imovel_id", sa.Integer(), sa.ForeignKey("imoveis.id"), nullable=False),
        sa.Column("nota", sa.Integer(), nullable=False),
        sa.Column("comentario", sa.Text(), nullable=True),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("nota >= 1 AND nota <= 5", name="ck_avaliacoes_nota_range"),
    )

def downgrade() -> None:
    op.drop_table("avaliacoes")
    op.drop_table("contratos")
