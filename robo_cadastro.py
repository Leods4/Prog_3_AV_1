from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

def executar_robo():
    print("🤖 A iniciar o robô de registo...")

    try:
        df = pd.read_excel('clientes_sofia.xlsx')
        if 'Status_Cadastro' not in df.columns:
            df['Status_Cadastro'] = ''
    except Exception as e:
        print(f"❌ Erro ao ler a folha de cálculo: {e}")
        return

    driver = webdriver.Chrome()
    driver.maximize_window()
    wait = WebDriverWait(driver, 5)

    for index, row in df.iterrows():
        try:
            print(f"🔄 A registar: {row['Nome']}...")
            
            driver.get('http://127.0.0.1:5000/')

            wait.until(EC.presence_of_element_located((By.ID, 'nome_input'))).send_keys(str(row['Nome']))
            driver.find_element(By.ID, 'telefone_input').send_keys(str(row['Telefone']))
            driver.find_element(By.ID, 'email_input').send_keys(str(row['Email']))
            driver.find_element(By.ID, 'valor_input').send_keys(str(row['Valor']))
            
            # --- A SUA SOLUÇÃO AQUI ---
            # Converte a data do Excel (que vem com horas e traços) para apenas números: DDMMAAAA
            # Exemplo: '2026-04-10' vira '10042026'
            data_limpa = pd.to_datetime(row['Vencimento']).strftime('%d%m%Y')
            
            # O Selenium digita apenas os números, e o Chrome formata a data perfeitamente!
            driver.find_element(By.ID, 'vencimento_input').send_keys(data_limpa)
            # ---------------------------

            driver.find_element(By.ID, 'btn_cadastrar').click()
            time.sleep(1)

            df.at[index, 'Status_Cadastro'] = 'Sucesso'
            print("✅ Sucesso!")

        except Exception as e:
            df.at[index, 'Status_Cadastro'] = f'Erro'
            print(f"❌ Erro no registo de {row['Nome']}: {e}")

    driver.quit()

    ficheiro_excel = 'clientes_sofia.xlsx'
    df.to_excel(ficheiro_excel, index=False)
    
    try:
        wb = load_workbook(ficheiro_excel)
        ws = wb.active
        preenchimento_verde = PatternFill(start_color="00FF00", end_color="00FF00", fill_type="solid")
        
        coluna_status = None
        for cell in ws[1]: 
            if cell.value == 'Status_Cadastro':
                coluna_status = cell.column
                break
                
        if coluna_status:
            for row_idx in range(2, ws.max_row + 1):
                celula = ws.cell(row=row_idx, column=coluna_status)
                if celula.value == 'Sucesso':
                    celula.fill = preenchimento_verde
                    
        wb.save(ficheiro_excel)
        print("🎨 Células formatadas a verde para os registos com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro ao tentar formatar as cores na folha de cálculo: {e}")

    print("🎉 Robô finalizado! Folha 'clientes_sofia.xlsx' atualizada.")

if __name__ == '__main__':
    executar_robo()