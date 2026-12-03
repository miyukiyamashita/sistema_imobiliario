from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class Avaliacao(Base):
    __tablename__ = "avaliacoes"
    __table_args__ = (
        CheckConstraint("nota >= 1 AND nota <= 5", name="ck_avaliacoes_nota_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    visita_id: Mapped[int] = mapped_column(ForeignKey("solicitacoes_visita.id"), unique=True, nullable=False)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    imovel_id: Mapped[int] = mapped_column(ForeignKey("imoveis.id"), nullable=False)
    nota: Mapped[int] = mapped_column(Integer, nullable=False)
    comentario: Mapped[str | None] = mapped_column(Text, nullable=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
