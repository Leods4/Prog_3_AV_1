import sqlite3
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

def gerar_relatorio_gerencial():
    print("📊 A iniciar a geração do relatório gerencial...")

    # 1. Conecta ao banco e extrai os dados (Requisito: Importação)
    try:
        conexao = sqlite3.connect('sistema.db')
        query = '''
            SELECT c.nome as Nome, c.telefone as Telefone, c.email as Email, 
                   f.valor as Valor, f.vencimento as Vencimento, f.status as Status_Pagamento
            FROM clientes c 
            JOIN faturas f ON c.id = f.cliente_id
        '''
        df_banco = pd.read_sql_query(query, conexao)
        conexao.close()
    except Exception as e:
        print(f"❌ Erro ao aceder ao banco de dados: {e}")
        return

    # 2. Lê a folha de cálculo principal que contém os resultados do RPA
    try:
        df_rpa = pd.read_excel('clientes_sofia.xlsx')
    except Exception as e:
        print(f"❌ Erro ao ler 'clientes_sofia.xlsx': {e}")
        return

    # 3. Faz a junção (Merge) dos dados do banco com os resultados do RPA
    # Garante que as colunas existem antes de fundir
    colunas_rpa = ['Nome']
    if 'Status_WhatsApp' in df_rpa.columns: colunas_rpa.append('Status_WhatsApp')
    if 'Data_Hora_Envio_WA' in df_rpa.columns: colunas_rpa.append('Data_Hora_Envio_WA')
    if 'Status_Email' in df_rpa.columns: colunas_rpa.append('Status_Email')
    if 'Data_Hora_Envio_Email' in df_rpa.columns: colunas_rpa.append('Data_Hora_Envio_Email')

    df_final = pd.merge(df_banco, df_rpa[colunas_rpa], on='Nome', how='left')

    # Preenche valores vazios com '-'
    df_final.fillna('-', inplace=True)

    arquivo_relatorio = 'faturas_relatorio_final.xlsx'

    # 4. Guarda os dados no Excel (Requisito: Exportação)
    df_final.to_excel(arquivo_relatorio, index=False)
    print("✅ Dados extraídos e consolidados com sucesso.")

    # 5. Formata a folha de cálculo (Requisito: Organização - Planilha bem formatada e clara)
    print("🎨 A aplicar formatação visual ao relatório...")
    try:
        wb = load_workbook(arquivo_relatorio)
        ws = wb.active
        
        # Formata Cabeçalho
        fonte_cabecalho = Font(bold=True, color="FFFFFF")
        preenchimento_cabecalho = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid") # Azul
        alinhamento_centro = Alignment(horizontal="center", vertical="center")
        
        for cell in ws[1]:
            cell.font = fonte_cabecalho
            cell.fill = preenchimento_cabecalho
            cell.alignment = alinhamento_centro
            
            # Ajusta a largura das colunas
            col_letter = cell.column_letter
            ws.column_dimensions[col_letter].width = 20

        # Cores para os status (Verde para sucesso, Vermelho para falha)
        fill_sucesso = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
        fill_falha = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
        
        # Procura as colunas de Status para aplicar as cores
        for col_idx, col_name in enumerate(df_final.columns, 1):
            if 'Status' in col_name:
                for row in range(2, ws.max_row + 1):
                    cell = ws.cell(row=row, column=col_idx)
                    if cell.value == 'Enviado' or cell.value == 'Sucesso':
                        cell.fill = fill_sucesso
                    elif 'Falhou' in str(cell.value) or 'Erro' in str(cell.value):
                        cell.fill = fill_falha

        wb.save(arquivo_relatorio)
        print(f"✨ Relatório finalizado e formatado! Guardado como '{arquivo_relatorio}'")
    except Exception as e:
        print(f"❌ Erro ao formatar o relatório: {e}")

if __name__ == '__main__':
    gerar_relatorio_gerencial()