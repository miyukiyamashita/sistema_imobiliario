import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.database import engine, Base

def rodar_seed():
    # Garante que as tabelas existam caso seja um banco novo
    Base.metadata.create_all(bind=engine)

    with engine.begin() as conn:
        # 1. Verifica se ja existem usuarios
        total_usuarios = conn.execute(text("SELECT COUNT(*) FROM usuarios")).scalar()
        if total_usuarios == 0:
            print("[SEED] Criando usuarios padrao (Admin, Proprietario, Cliente)...")
            # Gera hash usando passlib/bcrypt caso disponivel no projeto
            try:
                from passlib.context import CryptContext
                pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
                h_adm = pwd_ctx.hash("admin123")
                h_prop = pwd_ctx.hash("proprietario1234")
                h_cli = pwd_ctx.hash("cliente1234")
            except Exception:
                import hashlib
                h_adm = hashlib.sha256(b"admin123").hexdigest()
                h_prop = hashlib.sha256(b"proprietario1234").hexdigest()
                h_cli = hashlib.sha256(b"cliente1234").hexdigest()

            conn.execute(text("""
                INSERT INTO usuarios (nome, email, cpf, senha_hash, perfil, ativo)
                VALUES
                ('Administrador Futura', 'adm@gmail.com', '11111111111', :h_adm, 'CORRETOR_ADMIN', true),
                ('Proprietario Teste', 'proprietario@gmail.com', '22222222222', :h_prop, 'PROPRIETARIO', true),
                ('Cliente Teste', 'cliente@gmail.com', '33333333333', :h_cli, 'CLIENTE', true)
            """), {"h_adm": h_adm, "h_prop": h_prop, "h_cli": h_cli})
        else:
            print(f"[SEED] Usuarios ja existem ({total_usuarios} registros). Mantendo dados atuais.")

        # 2. Verifica se ja existe pelo menos 1 imovel publicado
        total_imoveis = conn.execute(text("SELECT COUNT(*) FROM imoveis")).scalar()
        if total_imoveis == 0:
            prop_id = conn.execute(text("SELECT id FROM usuarios WHERE perfil = 'PROPRIETARIO' LIMIT 1")).scalar()
            if prop_id:
                print("[SEED] Cadastrando imovel inicial de demonstracao...")
                conn.execute(text("""
                    INSERT INTO imoveis (
                        proprietario_id, tipo, finalidade, logradouro, numero, complemento,
                        bairro, cidade, estado, cep, area, valor, quartos, banheiros,
                        vagas_garagem, descricao, situacao_comercial, publicado, ativo
                    ) VALUES (
                        :pid, 'CASA', 'VENDA', 'Rua Halfeld', '500', 'Casa Principal',
                        'Centro', 'Juiz de Fora', 'MG', '36010002', 180.00, 650000.00,
                        3, 2, 2, 'Casa espacosa com acabamento moderno, pronta para morar.',
                        'DISPONIVEL', true, true
                    )
                """), {"pid": prop_id})
        else:
            print(f"[SEED] Imoveis ja existem ({total_imoveis} registros). Mantendo catalogo atual.")

if __name__ == "__main__":
    rodar_seed()
