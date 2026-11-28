from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.avaliacao import Avaliacao
from app.models.solicitacao_visita import SolicitacaoVisita
from app.schemas.avaliacao import AvaliacaoCriar

def criar_avaliacao(db: Session, cliente_id: int, dados: AvaliacaoCriar) -> Avaliacao:
    visita = db.get(SolicitacaoVisita, dados.visita_id)
    if not visita:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Visita não encontrada.")

    if visita.cliente_id != cliente_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas o cliente responsável pela visita pode avaliá-la (RN22).",
        )

    status_visita = visita.status.value if hasattr(visita.status, "value") else str(visita.status)
    if status_visita.upper() != "REALIZADA":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Somente visitas com status REALIZADA podem ser avaliadas (RN22).",
        )

    existente = db.scalar(select(Avaliacao).where(Avaliacao.visita_id == dados.visita_id))
    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Esta visita já foi avaliada anteriormente (RN22).",
        )

    avaliacao = Avaliacao(
        visita_id=dados.visita_id,
        cliente_id=cliente_id,
        imovel_id=visita.imovel_id,
        nota=dados.nota,
        comentario=dados.comentario.strip() if dados.comentario else None,
    )
    db.add(avaliacao)
    db.commit()
    db.refresh(avaliacao)
    return avaliacao

def listar_avaliacoes_imovel(db: Session, imovel_id: int) -> list[Avaliacao]:
    return list(
        db.scalars(
            select(Avaliacao).where(Avaliacao.imovel_id == imovel_id).order_by(Avaliacao.criado_em.desc())
        ).all()
    )

def listar_minhas_avaliacoes(db: Session, cliente_id: int) -> list[Avaliacao]:
    return list(
        db.scalars(
            select(Avaliacao).where(Avaliacao.cliente_id == cliente_id).order_by(Avaliacao.criado_em.desc())
        ).all()
    )
