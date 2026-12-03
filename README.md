# Futura Imóveis — Sistema de Gestão e Controle Imobiliário

Aplicação web desenvolvida para a disciplina **DCC117 — Modelagem de Sistemas (UFJF)** para centralizar o cadastro, divulgação, agendamento de visitas, negociação de propostas e registro de contratos imobiliários (venda e locação).

---

## Execução Rápida (Automática)

O projeto possui scripts que verificam o banco de dados, instalam dependências ausentes, populam os dados iniciais (caso o banco esteja vazio), iniciam os servidores e abrem o navegador automaticamente:

* **Windows:** Dê duplo clique no arquivo **`iniciar.bat`** na raiz do projeto.
* **Linux / macOS:** Execute no terminal:
  `chmod +x iniciar.sh && ./iniciar.sh`

### Endereços Locais
* **Aplicação Web (Front-end):** `http://localhost:5173`
* **Documentação da API (Swagger):** `http://127.0.0.1:8000/docs`

---

## Credenciais de Acesso para Teste

| Perfil | E-mail | Senha | Permissões Principais |
| :--- | :--- | :--- | :--- |
| **Corretor / Admin** | `adm@gmail.com` | `admin123` | Aprovar anúncios, gerenciar imóveis, confirmar visitas, responder propostas e registrar contratos PDF. |
| **Proprietário** | `proprietario@gmail.com` | `proprietario1234` | Submeter novos imóveis para análise e acompanhar propostas recebidas. |
| **Cliente** | `cliente2@gmail.com` | `cliente2` | Filtrar catálogo, agendar visitas, enviar propostas, aceitar contratos e avaliar visitas realizadas. |

---

## Execução Manual (Passo a Passo)

1. **Banco de Dados (PostgreSQL):** Inicie o serviço (`sudo service postgresql start` no Linux/WSL2).
2. **Back-end (FastAPI):**
   * `cd backend`
   * `python -m venv venv`
   * `venv\Scripts\activate` (Windows) ou `source venv/bin/activate` (Linux/Mac)
   * `pip install -r requirements.txt`
   * `python seed.py`
   * `uvicorn main:app --reload`
3. **Front-end (React + Vite):**
   * `cd frontend`
   * `npm install`
   * `npm run dev`

---

## Arquitetura e Tecnologias

* **Arquitetura:** Cliente-Servidor em 3 camadas (Apresentação, Aplicação e Persistência) comunicando-se via API REST (JSON e `multipart/form-data`) autenticada com **JWT**.
* **Front-end:** React, Vite, JavaScript, Tailwind CSS.
* **Back-end:** Python, FastAPI, Pydantic, SQLAlchemy, Alembic.
* **Banco de Dados:** PostgreSQL.
