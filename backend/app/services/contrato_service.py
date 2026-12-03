import os
import uuid
from datetime import date
from decimal import Decimal
from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.contrato import Contrato
from app.models.imovel import Imovel, SituacaoComercial
from app.models.notificacao import Notificacao
from app.models.proposta import Proposta
from app.models.usuario import PerfilUsuario, Usuario

UPLOAD_CONTRATOS_DIR = os.path.join("uploads", "contratos")

def _salvar_pdf(arquivo_pdf: UploadFile) -> str:
    if not arquivo_pdf.filename or not arquivo_pdf.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O documento contratual deve ser anexado em formato PDF.",
        )
    os.makedirs(UPLOAD_CONTRATOS_DIR, exist_ok=True)
    nome_arquivo = f"{uuid.uuid4()}.pdf"
    caminho_salvo = os.path.join(UPLOAD_CONTRATOS_DIR, nome_arquivo)
    with open(caminho_salvo, "wb") as f:
        f.write(arquivo_pdf.file.read())
    return f"/uploads/contratos/{nome_arquivo}"

def registrar_contrato(
    db: Session,
    corretor_id: int,
    proposta_id: int,
    tipo: str,
    valor_final: Decimal,
    data_inicio: date,
    data_termino: date | None,
    arquivo_pdf: UploadFile,
) -> Contrato:
    hoje = date.today()
    if data_inicio < hoje or data_inicio.year > hoje.year + 10:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A data de in\u00edcio da vig\u00eancia deve ser igual ou posterior a hoje.",
        )
    if data_termino is not None and data_termino <= data_inicio:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A data de t\u00e9rmino deve ser posterior \u00e0 data de in\u00edcio.",
        )

    proposta = db.get(Proposta, proposta_id)
    if not proposta:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proposta n\u00e3o encontrada.")

    status_prop = proposta.status.value if hasattr(proposta.status, "value") else str(proposta.status)
    if status_prop.upper() not in ("APROVADA", "ACEITA"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apenas propostas aceitas podem gerar contrato (RN19).",
        )

    existente = db.scalar(
        select(Contrato).where(Contrato.proposta_id == proposta_id, Contrato.status != "CANCELADO")
    )
    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Esta proposta j\u00e1 possui um contrato ativo (RN20).",
        )

    imovel = db.get(Imovel, proposta.imovel_id)
    if not imovel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Im\u00f3vel vinculado n\u00e3o encontrado.")

    caminho_pdf = _salvar_pdf(arquivo_pdf)
    tipo_norm = tipo.strip().upper()

    contrato = Contrato(
        proposta_id=proposta_id,
        imovel_id=imovel.id,
        corretor_id=corretor_id,
        tipo=tipo_norm,
        valor_final=valor_final,
        data_inicio=data_inicio,
        data_termino=data_termino,
        caminho_pdf=caminho_pdf,
        status="AGUARDANDO_ACEITE",
    )
    db.add(contrato)
    db.add(
        Notificacao(
            usuario_id=proposta.cliente_id,
            tipo="CONTRATO_ENVIADO",
            titulo="Contrato dispon\u00edvel para aceite",
            mensagem=f"A minuta do contrato do im\u00f3vel #{imovel.id} foi enviada para sua confer\u00eancia.",
        )
    )
    db.commit()
    db.refresh(contrato)
    return contrato

def responder_contrato(
    db: Session,
    contrato_id: int,
    cliente_id: int,
    acao: str,
    observacao: str | None = None,
) -> Contrato:
    contrato = db.get(Contrato, contrato_id)
    if not contrato:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contrato n\u00e3o encontrado.")

    proposta = db.get(Proposta, contrato.proposta_id)
    if not proposta or proposta.cliente_id != cliente_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Voc\u00ea n\u00e3o tem permiss\u00e3o para responder este contrato.")

    if contrato.status in ("ASSINADO", "CANCELADO"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Este contrato n\u00e3o pode mais ser alterado.")

    if acao == "ACEITAR":
        contrato.status = "ASSINADO"
        contrato.observacao_cliente = None
        imovel = db.get(Imovel, contrato.imovel_id)
        if imovel:
            imovel.situacao_comercial = SituacaoComercial.INDISPONIVEL
            imovel.publicado = False
        titulo_notif = "Contrato assinado pelo cliente"
        msg_notif = f"O contrato #{contrato.id} (Im\u00f3vel #{contrato.imovel_id}) foi aceito e assinado."
    else:
        if not observacao or not observacao.strip():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Informe o motivo ou ajuste desejado na revis\u00e3o.")
        contrato.status = "REVISAO_SOLICITADA"
        contrato.observacao_cliente = observacao.strip()
        titulo_notif = "Revis\u00e3o solicitada no contrato"
        msg_notif = f"O cliente pediu revis\u00e3o no contrato #{contrato.id}: {contrato.observacao_cliente}"

    admins = db.scalars(
        select(Usuario.id).where(Usuario.perfil == PerfilUsuario.CORRETOR_ADMIN, Usuario.ativo.is_(True))
    ).all()
    for admin_id in admins:
        db.add(Notificacao(usuario_id=admin_id, tipo="CONTRATO_ATUALIZADO", titulo=titulo_notif, mensagem=msg_notif))

    db.commit()
    db.refresh(contrato)
    return contrato

def cancelar_contrato(db: Session, contrato_id: int, usuario) -> Contrato:
    contrato = db.get(Contrato, contrato_id)
    if not contrato:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contrato n\u00e3o encontrado.")
    if contrato.status == "CANCELADO":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Este contrato j\u00e1 est\u00e1 cancelado.")

    proposta = db.get(Proposta, contrato.proposta_id)
    perfil = usuario.perfil.value if hasattr(usuario.perfil, "value") else str(usuario.perfil)
    if perfil != "CORRETOR_ADMIN" and (not proposta or proposta.cliente_id != usuario.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permiss\u00e3o para cancelar este contrato.")

    contrato.status = "CANCELADO"

    if proposta and hasattr(proposta.status, "__class__") and "RECUSADA" in proposta.status.__class__.__members__:
        proposta.status = proposta.status.__class__["RECUSADA"]

    imovel = db.get(Imovel, contrato.imovel_id)
    if imovel:
        imovel.situacao_comercial = SituacaoComercial.DISPONIVEL
        imovel.publicado = True

    db.commit()
    db.refresh(contrato)
    return contrato

def atualizar_pdf_contrato(
    db: Session,
    contrato_id: int,
    arquivo_pdf: UploadFile,
) -> Contrato:
    contrato = db.get(Contrato, contrato_id)
    if not contrato:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contrato n\u00e3o encontrado.")
    if contrato.status in ("ASSINADO", "CANCELADO"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Contratos assinados ou cancelados n\u00e3o podem ser substitu\u00eddos.")

    contrato.caminho_pdf = _salvar_pdf(arquivo_pdf)
    contrato.status = "AGUARDANDO_ACEITE"
    proposta = db.get(Proposta, contrato.proposta_id)
    if proposta:
        db.add(
            Notificacao(
                usuario_id=proposta.cliente_id,
                tipo="CONTRATO_ENVIADO",
                titulo="Contrato revisado dispon\u00edvel",
                mensagem=f"Uma nova vers\u00e3o do contrato #{contrato.id} foi enviada para seu aceite.",
            )
        )
    db.commit()
    db.refresh(contrato)
    return contrato

def listar_contratos(db: Session) -> list[Contrato]:
    return list(db.scalars(select(Contrato).order_by(Contrato.registrado_em.desc())).all())
