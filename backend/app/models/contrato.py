from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class Contrato(Base):
    __tablename__ = "contratos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    proposta_id: Mapped[int] = mapped_column(ForeignKey("propostas.id"), unique=True, nullable=False)
    imovel_id: Mapped[int] = mapped_column(ForeignKey("imoveis.id"), nullable=False)
    corretor_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    valor_final: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    data_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    data_termino: Mapped[date | None] = mapped_column(Date, nullable=True)
    caminho_pdf: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="AGUARDANDO_ACEITE")
    observacao_cliente: Mapped[str | None] = mapped_column(String(500), nullable=True)
    registrado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
