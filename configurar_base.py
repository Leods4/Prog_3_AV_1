import sqlite3
import pandas as pd

def criar_banco_de_dados():
    # Conecta (ou cria) o arquivo do banco de dados
    conexao = sqlite3.connect('sistema.db')
    cursor = conexao.cursor()

    # Cria a tabela de Clientes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT NOT NULL,
            email TEXT NOT NULL
        )
    ''')

    # Cria a tabela de Faturas (com Chave Estrangeira ligando ao cliente)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS faturas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            valor REAL NOT NULL,
            vencimento TEXT NOT NULL,
            status TEXT DEFAULT 'Pendente',
            FOREIGN KEY (cliente_id) REFERENCES clientes (id)
        )
    ''')

    conexao.commit()
    conexao.close()
    print("✅ Banco de dados 'sistema.db' criado com sucesso!")

def criar_planilha_clientes():
    # Dados fictícios para a planilha da funcionária Sofia (Agora apenas 3 clientes)
    dados = {
        'Nome': ['João Silva', 'Maria Souza', 'Carlos Oliveira'],
        'Telefone': ['48991662786', '48991662786', '48991662786'],
        'Email': ['leonardo.deoliveira@aluno.fmpsc.edu.br', 'leonardo.deoliveira@aluno.fmpsc.edu.br', 'leonardo.deoliveira@aluno.fmpsc.edu.br'],
        'Valor': [150.50, 200.00, 99.90],
        'Vencimento': ['2026-04-10', '2026-04-10', '2026-04-15']
    }

    # Transforma os dados em uma tabela (DataFrame) e salva em Excel (.xlsx)
    df = pd.DataFrame(dados)
    df.to_excel('clientes_sofia.xlsx', index=False, engine='openpyxl')
    print("✅ Planilha 'clientes_sofia.xlsx' criada com sucesso!")

# Executa as funções
if __name__ == '__main__':
    criar_banco_de_dados()
    criar_planilha_clientes()