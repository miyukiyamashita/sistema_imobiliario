import os
from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.dependencias import exigir_perfis, obter_usuario_atual
from app.database import get_db
from app.models.contrato import Contrato
from app.models.usuario import PerfilUsuario, Usuario
from app.schemas.contrato import ContratoResponder, ContratoResposta
from app.services import contrato_service

router = APIRouter(prefix="/contratos", tags=["Contratos (RF08)"])

@router.post("/", response_model=ContratoResposta, status_code=status.HTTP_201_CREATED)
def criar_contrato(
    proposta_id: int = Form(...),
    tipo: str = Form(...),
    valor_final: Decimal = Form(...),
    data_inicio: date = Form(...),
    data_termino: date | None = Form(None),
    arquivo_pdf: UploadFile = File(...),
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis(PerfilUsuario.CORRETOR_ADMIN)),
):
    return contrato_service.registrar_contrato(
        db, usuario.id, proposta_id, tipo, valor_final, data_inicio, data_termino, arquivo_pdf
    )

@router.get("/", response_model=list[ContratoResposta])
def listar(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return contrato_service.listar_contratos(db)

@router.patch("/{contrato_id}/responder", response_model=ContratoResposta)
def responder(
    contrato_id: int,
    dados: ContratoResponder,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis(PerfilUsuario.CLIENTE)),
):
    return contrato_service.responder_contrato(db, contrato_id, usuario.id, dados.acao, dados.observacao)

@router.patch("/{contrato_id}/cancelar", response_model=ContratoResposta)
def cancelar(
    contrato_id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_atual),
):
    return contrato_service.cancelar_contrato(db, contrato_id, usuario)

@router.patch("/{contrato_id}/pdf", response_model=ContratoResposta)
def reenviar_pdf(
    contrato_id: int,
    arquivo_pdf: UploadFile = File(...),
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis(PerfilUsuario.CORRETOR_ADMIN)),
):
    return contrato_service.atualizar_pdf_contrato(db, contrato_id, arquivo_pdf)

@router.get("/{contrato_id}/pdf")
def baixar_pdf_contrato(
    contrato_id: int,
    db: Session = Depends(get_db),
):
    contrato = db.get(Contrato, contrato_id)
    if not contrato or not contrato.caminho_pdf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contrato não encontrado.")
    caminho_disco = contrato.caminho_pdf.lstrip("/").replace("/", os.sep)
    if not os.path.exists(caminho_disco):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Arquivo PDF não encontrado no servidor.")
    return FileResponse(
        path=caminho_disco,
        media_type="application/pdf",
        filename=f"contrato_{contrato.id}.pdf",
    )
