import smtplib
from email.message import EmailMessage
import pandas as pd
import os
from datetime import datetime
import segredos

def enviar_emails():
    print("📧 A iniciar o envio de e-mails em segundo plano...")

    # 1. Lê a folha de cálculo de clientes
    try:
        df = pd.read_excel('clientes_sofia.xlsx')
        if 'Status_Email' not in df.columns:
            df['Status_Email'] = 'Pendente'
    except Exception as e:
        print(f"❌ Erro ao ler a folha de cálculo: {e}")
        return

    # --- MUDANÇA AQUI: Caminho exato da pasta de boletos ---
    pasta_boletos = r'C:\Users\Stuff\Documents\avaliacao_rafael\boletos'

    # Trava de segurança para avisar se a pasta estiver errada
    if not os.path.exists(pasta_boletos):
        print(f"❌ ERRO FATAL: O Python não conseguiu encontrar a pasta: {pasta_boletos}")
        return

    # 2. Configurações do servidor SMTP
    servidor_smtp = 'smtp.gmail.com'
    porta = 465 

    try:
        print("⏳ A conectar ao servidor do Google...")
        servidor = smtplib.SMTP_SSL(servidor_smtp, porta)
        servidor.login(segredos.MEU_EMAIL, segredos.MINHA_SENHA)
        print("✅ Conectado com sucesso!")
    except Exception as e:
        print(f"❌ Falha ao conectar. Erro: {e}")
        return

    # 3. Ciclo para enviar os e-mails
    for index, row in df.iterrows():
        nome = str(row['Nome'])
        email_destino = str(row['Email']).strip()
        valor = row['Valor']
        vencimento = row['Vencimento']

        # Só envia se estiver Pendente
        status_atual = str(row.get('Status_Email', 'Pendente')).strip()
        if status_atual == 'Enviado':
            print(f"⏭️ A saltar {nome}: E-mail já enviado anteriormente.")
            continue

        print(f"📨 A preparar e-mail para {nome}...")

        # Procura o ficheiro PDF do cliente
        nome_limpo = "".join([c for c in nome if c.isalpha() or c.isspace()]).rstrip()
        nome_arquivo = None
        
        # Procura o ficheiro na pasta
        for ficheiro in os.listdir(pasta_boletos):
            if nome_limpo.replace(' ', '_').lower() in ficheiro.lower():
                nome_arquivo = ficheiro
                break

        if not nome_arquivo:
            print(f"⚠️ PDF não encontrado para {nome}. A saltar.")
            df.at[index, 'Status_Email'] = 'Falhou - PDF não encontrado'
            continue

        caminho_pdf = os.path.join(pasta_boletos, nome_arquivo)

        # Monta o e-mail
        msg = EmailMessage()
        msg['Subject'] = f'A tua Fatura Chegou - {nome}'
        msg['From'] = segredos.MEU_EMAIL
        msg['To'] = email_destino
        
        conteudo = f"""
        Olá {nome}, tudo bem?
        
        Segue em anexo a tua fatura no valor de R$ {valor:.2f}, com vencimento para o dia {vencimento}.
        Podes realizar o pagamento fazendo scan do QR Code PIX presente no documento em PDF.
        
        Qualquer dúvida, estamos à disposição.
        
        Atenciosamente,
        Equipa Sofia LTDA
        """
        msg.set_content(conteudo)

        # Anexa o PDF
        with open(caminho_pdf, 'rb') as f:
            dados_pdf = f.read()
            msg.add_attachment(dados_pdf, maintype='application', subtype='pdf', filename=nome_arquivo)

        # Envia
        try:
            servidor.send_message(msg)
            df.at[index, 'Status_Email'] = 'Enviado'
            df.at[index, 'Data_Hora_Envio_Email'] = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            print("✅ Enviado com sucesso!")
        except Exception as e:
            print(f"❌ Erro ao enviar para {nome}: {e}")
            df.at[index, 'Status_Email'] = f'Falhou: {str(e)}'

    servidor.quit()

    # Atualiza a folha de cálculo principal
    df.to_excel('clientes_sofia.xlsx', index=False)
    print("📁 Folha 'clientes_sofia.xlsx' atualizada com os status de e-mail.")

if __name__ == '__main__':
    enviar_emails()