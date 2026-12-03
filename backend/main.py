from pathlib import Path
from fastapi.staticfiles import StaticFiles

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.routers import contratos, avaliacoes
from app.routers.usuarios import router as usuarios_router
from app.routers.auth import router as auth_router
from app.routers.imoveis import router as imoveis_router
from app.routers.solicitacoes import router as solicitacoes_router
from app.routers.notificacoes import router as notificacoes_router
from app.routers.solicitacoes_visita import router as solicitacoes_visita_router
from app.routers.propostas import router as propostas_router
from app.database import testar_conexao


app = FastAPI(
    title="API Futura Imóveis",
    description="Sistema de Gestão e Controle Imobiliário",
    version="1.0.0"
)


# Configuração de CORS para o frontend React
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=[
        "GET",
        "POST",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
    ],
)


# Registro das rotas

Path("uploads").mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(usuarios_router)
app.include_router(auth_router)
app.include_router(solicitacoes_router)
app.include_router(notificacoes_router)
app.include_router(solicitacoes_visita_router)
app.include_router(propostas_router)
app.include_router(imoveis_router)
app.include_router(contratos.router)
app.include_router(avaliacoes.router)


@app.get("/")
def inicio():
    return {
        "mensagem": "API Futura Imóveis funcionando!"
    }


@app.get("/health/database")
def verificar_banco():
    try:
        banco = testar_conexao()

        return {
            "status": "conectado",
            "banco": banco,
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Não foi possível conectar ao banco de dados."
        )
