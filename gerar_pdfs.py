import sqlite3
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
import qrcode
import os
# Importação do Código de Barras
from reportlab.graphics.barcode import code128

def gerar_boletos():
    print("📄 Iniciando geração de boletos em PDF...")

    pasta_saida = r'C:\Users\Stuff\Documents\avaliacao_rafael\boletos'
    if not os.path.exists(pasta_saida):
        os.makedirs(pasta_saida)
        print(f"📂 Pasta '{pasta_saida}' criada.")

    try:
        conn = sqlite3.connect('sistema.db')
        query = """
            SELECT 
                f.id as id_fatura,
                f.valor,
                f.vencimento,
                f.status as status_pagamento,
                c.id as cliente_id,
                c.nome,
                c.email,
                c.telefone
            FROM faturas f
            JOIN clientes c ON f.cliente_id = c.id
        """
        df_faturas = pd.read_sql_query(query, conn)
        conn.close()
    except Exception as e:
        print(f"❌ Erro ao acessar o banco de dados: {e}")
        return

    if df_faturas.empty:
        print("⚠️ Nenhuma fatura encontrada no banco de dados.")
        return

    for index, fatura in df_faturas.iterrows():
        try:
            nome_limpo = "".join([c for c in fatura['nome'] if c.isalpha() or c.isspace()]).rstrip()
            nome_arquivo = f"boleto_{nome_limpo.replace(' ', '_').lower()}.pdf"
            
            caminho_completo = os.path.join(pasta_saida, nome_arquivo).replace('/', '\\')
            
            print(f"📋 Gerando: {nome_arquivo}...")

            canvas_boleto = canvas.Canvas(caminho_completo, pagesize=A4)
            width, height = A4 

            margem_esquerda = 2 * cm
            topo = height - (2 * cm)

            logo_path = "logo.png"
            if os.path.exists(logo_path):
                canvas_boleto.drawImage(logo_path, margem_esquerda, topo - 1 * cm, width=3*cm, height=1.5*cm, mask='auto')
            else:
                canvas_boleto.setFont("Helvetica-BoldOblique", 10)
                canvas_boleto.setFillColorRGB(0.5, 0.5, 0.5)
                canvas_boleto.drawString(margem_esquerda, topo - 0.5 * cm, "[LOGO DA EMPRESA - Crie logo.png]")
                canvas_boleto.setFillColorRGB(0, 0, 0)

            canvas_boleto.setFont("Helvetica-Bold", 16)
            canvas_boleto.drawString( margem_esquerda + 4*cm, topo - 0.5 * cm, "SOFIA - Soluções Financeiras Integradas")
            
            canvas_boleto.setFont("Helvetica", 10)
            canvas_boleto.drawString(margem_esquerda + 4*cm, topo - 1.0 * cm, "CNPJ: 00.000.000/0001-00")
            canvas_boleto.drawString(margem_esquerda + 4*cm, topo - 1.4 * cm, "Rua da Automação, 123 - Tecnologia/SP")

            canvas_boleto.line(margem_esquerda, topo - 2*cm, width - margem_esquerda, topo - 2*cm)

            y_dados = topo - 3 * cm
            canvas_boleto.setFont("Helvetica-Bold", 14)
            canvas_boleto.drawCentredString(width/2, y_dados, f"DEMONSTRATIVO DE COBRANÇA - FATURA Nº {fatura['id_fatura']}")

            y_dados -= 1.5 * cm
            canvas_boleto.setFont("Helvetica-Bold", 12)
            canvas_boleto.drawString(margem_esquerda, y_dados, "DADOS DO CLIENTE")
            
            canvas_boleto.setFont("Helvetica", 11)
            y_dados -= 0.6 * cm
            canvas_boleto.drawString(margem_esquerda, y_dados, f"Nome: {fatura['nome']}")
            y_dados -= 0.5 * cm
            canvas_boleto.drawString(margem_esquerda, y_dados, f"CPF/CNPJ: ***.000.***-**")
            y_dados -= 0.5 * cm
            canvas_boleto.drawString(margem_esquerda, y_dados, f"E-mail: {fatura['email']}")
            y_dados -= 0.5 * cm
            canvas_boleto.drawString(margem_esquerda, y_dados, f"Telefone: {fatura['telefone']}")

            y_fatura = y_dados - 1.5 * cm
            canvas_boleto.setFillColorRGB(0.95, 0.95, 0.95)
            canvas_boleto.rect(margem_esquerda, y_fatura - 1.8 * cm, width - (2*margem_esquerda), 2.5 * cm, fill=1, stroke=0)
            canvas_boleto.setFillColorRGB(0, 0, 0)

            y_text_fatura = y_fatura
            canvas_boleto.setFont("Helvetica-Bold", 12)
            canvas_boleto.drawString(margem_esquerda + 0.5*cm, y_text_fatura, "DETALHES DA FATURA")
            
            canvas_boleto.setFont("Helvetica-Bold", 14)
            canvas_boleto.setFillColorRGB(0.7, 0, 0)
            formatted_valor = f"R$ {fatura['valor']:,.2f}".replace(',','v').replace('.',',').replace('v','.')
            canvas_boleto.drawRightString(width - margem_esquerda - 0.5*cm, y_text_fatura, f"VALOR TOTAL: {formatted_valor}")
            canvas_boleto.setFillColorRGB(0, 0, 0)

            canvas_boleto.setFont("Helvetica", 11)
            y_text_fatura -= 0.8 * cm
            data_venc_formatada = pd.to_datetime(fatura['vencimento']).strftime('%d/%m/%Y')
            canvas_boleto.drawString(margem_esquerda + 0.5*cm, y_text_fatura, f"Data de Vencimento: {data_venc_formatada}")
            canvas_boleto.drawRightString(width - margem_esquerda - 0.5*cm, y_text_fatura, f"Status: {fatura['status_pagamento'].upper()}")

            y_instrucoes = y_fatura - 2.8 * cm
            canvas_boleto.setFont("Helvetica-Bold", 10)
            canvas_boleto.drawString(margem_esquerda, y_instrucoes, "INSTRUÇÕES DE PAGAMENTO:")
            canvas_boleto.setFont("Helvetica", 9)
            canvas_boleto.drawString(margem_esquerda, y_instrucoes - 0.5*cm, "- Pague preferencialmente via PIX usando o QR Code abaixo para compensação imediata.")
            canvas_boleto.drawString(margem_esquerda, y_instrucoes - 0.9*cm, "- Após o vencimento, incidirão multa de 2% e juros de 1% ao mês.")

            y_pagamento = 7 * cm

            canvas_boleto.setDash(1, 2)
            canvas_boleto.line(0, y_pagamento + 1*cm, width, y_pagamento + 1*cm)
            canvas_boleto.setDash()

            canvas_boleto.setFont("Helvetica-Oblique", 8)
            canvas_boleto.drawCentredString(width/2, y_pagamento + 0.6*cm, "Corte na linha pontilhada - Recibo do Sacado")

            conteudo_pix = f"PIX estático SOFIA | Fatura:{fatura['id_fatura']} | Cliente:{fatura['nome']} | Valor:{fatura['valor']}"
            qr = qrcode.make(conteudo_pix)
            
            qr_filename = f"temp_qr_{fatura['id_fatura']}.png"
            qr.save(qr_filename)
            
            canvas_boleto.drawImage(qr_filename, margem_esquerda, y_pagamento - 3.5*cm, width=4*cm, height=4*cm)
            
            canvas_boleto.setFont("Helvetica-Bold", 10)
            canvas_boleto.drawString(margem_esquerda + 0.5*cm, y_pagamento - 4.0*cm, "Pague com PIX")

            os.remove(qr_filename)

            # --- MUDANÇA AQUI: Código de Barras Tradicional ---
            id_fatura_str = str(fatura['id_fatura']).zfill(6)
            valor_limpo = str(int(fatura['valor'] * 100)).zfill(10)
            linha_digitavel = f"0019000009 00000000000 {id_fatura_str} 00000 {valor_limpo}"
            
            canvas_boleto.setFont("Helvetica", 9)
            canvas_boleto.drawString( margem_esquerda + 5*cm, y_pagamento - 1.2*cm, linha_digitavel)

            barcode_value = f"0019{id_fatura_str}{valor_limpo}"
            bar = code128.Code128(barcode_value, barHeight=1.5*cm, barWidth=0.5)
            
            # Usando drawOn para desenhar diretamente no canvas (evita o erro do Group/Drawing)
            bar.drawOn(canvas_boleto, margem_esquerda + 5*cm, y_pagamento - 3.0*cm)
            # -------------------------------------------------
            
            canvas_boleto.setFont("Helvetica", 7)
            canvas_boleto.drawString(margem_esquerda + 5*cm, y_pagamento - 3.4*cm, f"Autenticação Mecânica - Código: {barcode_value}")

            canvas_boleto.showPage()
            canvas_boleto.save()

        except Exception as e:
            print(f"❌ Erro ao gerar boleto para {fatura['nome']}: {e}")

    print(f"🎉 Processo finalizado. PDFs salvos na pasta '{pasta_saida}'.")

if __name__ == '__main__':
    gerar_boletos()