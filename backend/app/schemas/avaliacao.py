from datetime import datetime
from pydantic import BaseModel, Field

class AvaliacaoCriar(BaseModel):
    visita_id: int
    nota: int = Field(..., ge=1, le=5, description="Nota inteira de 1 a 5")
    comentario: str | None = None

class AvaliacaoResposta(BaseModel):
    id: int
    visita_id: int
    cliente_id: int
    imovel_id: int
    nota: int
    comentario: str | None
    criado_em: datetime

    model_config = {"from_attributes": True}
