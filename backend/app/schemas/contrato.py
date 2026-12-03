from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field

class ContratoResponder(BaseModel):
    acao: Literal["ACEITAR", "REVISAR"]
    observacao: str | None = Field(default=None, max_length=500)

class ContratoResposta(BaseModel):
    id: int
    proposta_id: int
    imovel_id: int
    corretor_id: int
    tipo: str
    valor_final: Decimal
    data_inicio: date
    data_termino: date | None
    caminho_pdf: str
    status: str
    observacao_cliente: str | None = None
    registrado_em: datetime
    model_config = {"from_attributes": True}
