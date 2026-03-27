from flask import Flask, render_template, request, redirect, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "chave_super_secreta" # Necessário para exibir mensagens de sucesso/erro

# Função para conectar ao banco
def obter_conexao():
    conexao = sqlite3.connect('sistema.db')
    conexao.row_factory = sqlite3.Row
    return conexao

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/cadastrar', methods=['POST'])
def cadastrar():
    nome = request.form['nome']
    telefone = request.form['telefone']
    email = request.form['email']
    valor = request.form['valor']
    vencimento = request.form['vencimento']

    conexao = obter_conexao()
    cursor = conexao.cursor()

    try:
        # 1. Insere o cliente
        cursor.execute("INSERT INTO clientes (nome, telefone, email) VALUES (?, ?, ?)", (nome, telefone, email))
        cliente_id = cursor.lastrowid # Pega o ID do cliente que acabou de ser criado

        # 2. Insere a fatura vinculada a esse cliente
        cursor.execute("INSERT INTO faturas (cliente_id, valor, vencimento) VALUES (?, ?, ?)", (cliente_id, valor, vencimento))
        
        conexao.commit()
        flash("Cadastro realizado com sucesso!", "success")
    except Exception as e:
        conexao.rollback()
        flash(f"Erro ao cadastrar: {e}", "danger")
    finally:
        conexao.close()

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)