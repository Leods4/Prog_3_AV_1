import subprocess
import time

def executar_script(nome_arquivo):
    print(f"\n{'='*50}")
    print(f"🚀 INICIANDO: {nome_arquivo}")
    print(f"{'='*50}")
    
    # Roda o arquivo Python e espera ele terminar
    resultado = subprocess.run(['python', nome_arquivo])
    
    if resultado.returncode == 0:
        print(f"\n✅ {nome_arquivo} concluído com sucesso!")
        time.sleep(2) # Pausa dramática de 2 segundos antes do próximo
    else:
        print(f"\n❌ Erro ao executar {nome_arquivo}. Interrompendo o processo mestre.")
        exit()

def executar_esteira_completa():
    print("🌟 BEM-VINDO AO SISTEMA DE AUTOMAÇÃO FINANCEIRA 🌟")
    print("Certifique-se de que o seu servidor web (app.py) está rodando em outro terminal!")
    time.sleep(3)

    # Ordem exata de execução do projeto
    passos = [
        'robo_cadastro.py',    # Parte 1: Lê planilha e cadastra no site
        'gerar_pdfs.py',       # Parte 2: Puxa do banco e gera PDFs com QR Code
        'enviar_whatsapp.py',  # Parte 3: Envia PDFs via WhatsApp
        'enviar_email.py',     # Parte 4: Envia PDFs via E-mail
        'gerar_relatorio.py'   # Parte 5: Exporta o relatório final
    ]

    for passo in passos:
        executar_script(passo)

    print(f"\n{'='*50}")
    print("🎉 ESTEIRA DE AUTOMAÇÃO FINALIZADA COM 100% DE SUCESSO! 🎉")
    print(f"{'='*50}")

if __name__ == '__main__':
    executar_esteira_completa()