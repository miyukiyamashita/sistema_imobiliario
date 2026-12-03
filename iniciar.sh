#!/usr/bin/env bash
set -e

echo "==================================================="
echo "  FUTURA IMOVEIS - PREPARANDO AMBIENTE LOCAL"
echo "==================================================="

echo "[1/4] Verificando PostgreSQL..."
if command -v service >/dev/null 2>&1; then
  sudo service postgresql start >/dev/null 2>&1 || true
fi

echo "[2/4] Configurando Back-end (FastAPI)..."
cd backend
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi
source venv/bin/activate
pip install -q -r requirements.txt
python seed.py
uvicorn main:app --reload &
BACK_PID=$!
cd ..

echo "[3/4] Configurando Front-end (React/Vite)..."
cd frontend
if [ ! -d "node_modules" ]; then
  npm install
fi
npm run dev &
FRONT_PID=$!
cd ..

echo "[4/4] Abrindo navegador em http://localhost:5173 ..."
sleep 4
if command -v xdg-open >/dev/null 2>&1; then
  xdg-open http://localhost:5173 >/dev/null 2>&1 || true
elif command -v open >/dev/null 2>&1; then
  open http://localhost:5173 >/dev/null 2>&1 || true
fi

echo "Sistema em execucao! Pressione Ctrl+C para encerrar."
trap "kill $BACK_PID $FRONT_PID 2>/dev/null || true" EXIT
wait
