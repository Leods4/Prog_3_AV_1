import pandas as pd
from selenium import webdriver
import pyautogui
import pyperclip
import time
import urllib.parse
import os
import csv
from datetime import datetime

def enviar_mensagens_whatsapp():
    print("📱 A iniciar o robô do WhatsApp com Visão Computacional (PyAutoGUI)...")

    # 1. Lê os dados da folha de cálculo
    try:
        df = pd.read_excel('clientes_sofia.xlsx')
        if 'Status_WhatsApp' not in df.columns:
            df['Status_WhatsApp'] = 'Pendente'
    except Exception as e:
        print(f"❌ Erro ao ler a folha de cálculo: {e}")
        return

    erros = []
    
    # --- CAMINHO EXATO COM CONTRABARRAS ---
    # O 'r' antes das aspas garante que o Python lê as contrabarras como texto literal
    pasta_boletos = r'C:\Users\Stuff\Documents\avaliacao_rafael\boletos'

    # Trava de segurança para garantir que a pasta existe antes de abrir o Chrome
    if not os.path.exists(pasta_boletos):
        print(f"❌ ERRO FATAL: O Python não conseguiu encontrar a pasta: {pasta_boletos}")
        print("Verifica se o caminho está 100% correto no teu computador.")
        return

    # Abre o navegador
    driver = webdriver.Chrome()
    driver.maximize_window() 
    
    print("⏳ Por favor, faz scan ao QR Code do WhatsApp Web se for solicitado. O robô vai esperar 15 segundos...")
    driver.get("https://web.whatsapp.com/")
    time.sleep(15) 

    for index, row in df.iterrows():
        nome = str(row['Nome'])
        telefone = str(row['Telefone']).strip()
        valor = row['Valor']
        
        status_atual = str(row.get('Status_WhatsApp', 'Pendente')).strip()
        if status_atual == 'Enviado':
            print(f"⏭️ A saltar {nome}: Mensagem já enviada anteriormente.")
            continue

        telefone_numerico = ''.join(filter(str.isdigit, telefone))
        
        if len(telefone_numerico) != 11:
            print(f"⚠️ Erro de validação para {nome}: {telefone} não é válido.")
            data_hora = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            erros.append([nome, telefone, "Telefone inválido (deve conter 11 dígitos com DDD)", data_hora])
            df.at[index, 'Status_WhatsApp'] = 'Falhou - Telefone Inválido'
            continue 

        try:
            print(f"📨 A preparar envio para {nome}...")
            
            mensagem = f"Olá {nome}! A tua fatura no valor de R$ {valor:.2f} já está disponível. Segue o boleto em anexo. Podes pagar via PIX utilizando o QR Code. Obrigado!"
            texto_codificado = urllib.parse.quote(mensagem)
            
            link = f"https://web.whatsapp.com/send?phone=55{telefone_numerico}&text={texto_codificado}"
            driver.get(link)
            
            time.sleep(8)

            # PASSO 1: Procurar e clicar no botão de Anexar
            print("🔍 A procurar o botão de anexo na tela...")
            posicao_anexo = pyautogui.locateCenterOnScreen('btn_anexo.png', confidence=0.8)
            if posicao_anexo is not None:
                pyautogui.click(posicao_anexo)
                time.sleep(1.5) 
            else:
                raise Exception("Imagem 'btn_anexo.png' não encontrada no ecrã.")

            # PASSO 2: Procurar e clicar no botão de Documento
            print("🔍 A procurar a opção 'Documento'...")
            posicao_doc = pyautogui.locateCenterOnScreen('btn_documento.png', confidence=0.7)
            if posicao_doc is not None:
                pyautogui.click(posicao_doc)
                time.sleep(2) 
            else:
                raise Exception("Imagem 'btn_documento.png' não encontrada no ecrã.")

            # PASSO 3: Encontrar o ficheiro e preparar o caminho com CONTRABARRAS
            nome_limpo = "".join([c for c in nome if c.isalpha() or c.isspace()]).rstrip()
            ficheiro_encontrado = None
            
            # Procura o ficheiro na pasta
            for ficheiro in os.listdir(pasta_boletos):
                if nome_limpo.replace(' ', '_').lower() in ficheiro.lower():
                    ficheiro_encontrado = ficheiro
                    break
            
            if not ficheiro_encontrado:
                raise Exception("Ficheiro PDF não encontrado para este cliente.")

            # O os.path.join no Windows cria o caminho usando '\' naturalmente
            caminho_pdf = os.path.join(pasta_boletos, ficheiro_encontrado)
            
            # Garante que qualquer barra invertida seja substituída pela contrabarra nativa do Windows
            caminho_pdf_final = caminho_pdf.replace('/', '\\')

            print(f"📋 A colar o caminho do ficheiro: {caminho_pdf_final}")
            
            # Usa pyperclip para Copiar e Colar (Ctrl+V)
            pyperclip.copy(caminho_pdf_final) 
            time.sleep(0.5)
            pyautogui.hotkey('ctrl', 'v') 
            time.sleep(0.5)
            pyautogui.press('enter')
            
            time.sleep(4) 
            
            # PASSO 4: Procurar e clicar no botão de Enviar
            print("🔍 A procurar o botão de enviar...")
            posicao_enviar = pyautogui.locateCenterOnScreen('btn_enviar.png', confidence=0.7)
            if posicao_enviar is not None:
                pyautogui.click(posicao_enviar)
            else:
                print("⚠️ Botão de enviar não encontrado, a tentar enviar com a tecla Enter.")
                pyautogui.press('enter')
            
            time.sleep(4) 
            
            df.at[index, 'Status_WhatsApp'] = 'Enviado'
            df.at[index, 'Data_Hora_Envio_WA'] = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            print("✅ Enviado com sucesso!")

        except Exception as e:
            print(f"❌ Erro ao enviar para {nome}: {e}")
            data_hora = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
            erros.append([nome, telefone, str(e), data_hora])
            df.at[index, 'Status_WhatsApp'] = 'Falhou'

    driver.quit()

    df.to_excel('clientes_sofia.xlsx', index=False)

    if erros:
        with open('erros_whatsapp.csv', mode='w', newline='', encoding='utf-8') as arquivo_csv:
            writer = csv.writer(arquivo_csv)
            writer.writerow(['Nome', 'Telefone', 'Erro', 'Data_Hora']) 
            writer.writerows(erros)
        print("📝 Ficheiro 'erros_whatsapp.csv' atualizado com os registos de falha.")

if __name__ == '__main__':
    enviar_mensagens_whatsapp()