from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencias import exigir_perfis, obter_usuario_atual
from app.database import get_db
from app.models.usuario import PerfilUsuario, Usuario
from app.schemas.avaliacao import AvaliacaoCriar, AvaliacaoResposta
from app.services import avaliacao_service

router = APIRouter(prefix="/avaliacoes", tags=["Avaliações (RF09)"])

@router.post("/", response_model=AvaliacaoResposta, status_code=status.HTTP_201_CREATED)
def avaliar_visita(
    dados: AvaliacaoCriar,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis(PerfilUsuario.CLIENTE)),
):
    return avaliacao_service.criar_avaliacao(db, usuario.id, dados)

@router.get("/minhas", response_model=list[AvaliacaoResposta])
def minhas_avaliacoes(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return avaliacao_service.listar_minhas_avaliacoes(db, usuario.id)

@router.get("/imovel/{imovel_id}", response_model=list[AvaliacaoResposta])
def avaliacoes_por_imovel(imovel_id: int, db: Session = Depends(get_db)):
    return avaliacao_service.listar_avaliacoes_imovel(db, imovel_id)
