@echo off
title Futura Imoveis - Inicializador Automatico
echo ===================================================
echo   FUTURA IMOVEIS - PREPARANDO AMBIENTE LOCAL
echo ===================================================

echo.
echo [1/5] Verificando PostgreSQL (WSL2)...
wsl -e bash -c "sudo service postgresql status || sudo service postgresql start" >nul 2>&1

echo [2/5] Verificando ambiente Python (Back-end)...
cd backend
if not exist "venv" (
    echo Criando ambiente virtual Python...
    python -m venv venv
)
call venv\Scripts\activate
pip install -q -r requirements.txt

echo [3/5] Verificando banco de dados e dados iniciais...
python seed.py
cd ..

echo [4/5] Verificando dependencias Node.js (Front-end)...
cd frontend
if not exist "node_modules" (
    echo Instalando pacotes npm...
    call npm install
)
cd ..

echo [5/5] Iniciando servidores e abrindo navegador...
start "Futura Imoveis - Back-end (FastAPI)" cmd /k "cd backend && call venv\Scripts\activate && uvicorn main:app --reload"
start "Futura Imoveis - Front-end (React)" cmd /k "cd frontend && npm run dev"

timeout /t 4 /nobreak >nul
start http://localhost:5173

echo.
echo Sistema iniciado! Acesse: http://localhost:5173
echo Swagger API: http://127.0.0.1:8000/docs
pause
