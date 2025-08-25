import tkinter as tk
from tkinter import messagebox
import os
import pdfplumber
import pandas as pd
from datetime import datetime
import re
import matplotlib.pyplot as plt
        
def abrir_janela_analise():
    def converter_pdf_e_analisar():
        data = entrada_data.get().strip()
        try:
            data_formatada = datetime.strptime(data, "%d/%m/%Y").strftime("%d-%m-%Y")
        except:
            messagebox.showerror("Erro", "Data inválida. Use o formato dd/mm/aaaa.")
            return

        pasta_origem = os.path.expanduser(f"~/Downloads/Relatorios_{data_formatada}")
        pasta_destino = os.path.join(os.getcwd(), "csv", f"Relatorios_{data_formatada}")
        os.makedirs(pasta_destino, exist_ok=True)

        if not os.path.exists(pasta_origem):
            messagebox.showerror("Erro", f"Pasta de origem não encontrada:\n{pasta_origem}")
            return

        todos_dados = []
        for arquivo in os.listdir(pasta_origem):
            if arquivo.lower().endswith(".pdf"):
                match = re.search(r"Relatorio_(.+)\.pdf", arquivo, re.IGNORECASE)
                vendedor = match.group(1) if match else "Desconhecido"
                with pdfplumber.open(os.path.join(pasta_origem, arquivo)) as pdf:
                    for pagina in pdf.pages:
                        texto = pagina.extract_text()
                        if not texto:
                            continue
                        linhas = texto.splitlines()
                        nome_cliente = None
                        coleta_parcelas = False
                        for idx, linha in enumerate(linhas):
                            # Detecta linha de cabeçalho de parcelas
                            if re.match(r"^Parcela\s+", linha):
                                coleta_parcelas = True
                                # O nome do cliente costuma estar UMA linha acima do cabeçalho:
                                nome_cliente = linhas[idx-1].strip() if idx > 0 else "Desconhecido"
                                continue
                            if coleta_parcelas:
                                partes = linha.split()
                                # Checa se é uma linha de parcela típica
                                if len(partes) >= 7 and re.match(r"\d+/\d+", partes[0]) and re.match(r"\d{2}/\d{2}/\d{2,4}", partes[2]):
                                    try:
                                        vencto = partes[2]
                                        saldo = partes[-1]
                                        saldo_float = float(saldo.replace("R$", "").replace(".", "").replace(",", "."))
                                        todos_dados.append({
                                            "Cliente": nome_cliente,
                                            "Vendedor": vendedor,
                                            "Vencto.": datetime.strptime(vencto, "%d/%m/%Y").strftime("%Y-%m-%d"),
                                            "Saldo(R$)": saldo_float
                                        })
                                    except Exception as e:
                                        continue
                                # Se linha vazia, terminou o bloco de parcelas
                                elif linha.strip() == "" or re.match(r"^TOTAL", linha):
                                    coleta_parcelas = False

        if not todos_dados:
            messagebox.showinfo("Aviso", "Nenhum dado válido foi encontrado.")
            return

        # Salva CSV consolidado
        df = pd.DataFrame(todos_dados)
        caminho_saida = os.path.join(pasta_destino, "relatorio_consolidado.csv")
        df.to_csv(caminho_saida, index=False, sep=';')
        messagebox.showinfo("Sucesso", f"CSV gerado em:\n{caminho_saida}")

        # --- ANÁLISE AUTOMÁTICA ---
        df["Saldo(R$)"] = df["Saldo(R$)"].astype(float)
        df["Vencto."] = pd.to_datetime(df["Vencto."], format="%Y-%m-%d")

        top_saldo = df.sort_values(by="Saldo(R$)", ascending=False).head(10)
        top_venc = df.sort_values(by="Vencto.", ascending=False).head(10)

        nova_janela = tk.Toplevel()
        nova_janela.title("Top 10 Débitos")
        nova_janela.configure(bg="white")
        tk.Label(nova_janela, text="TOP 10 - SALDO", font=("Arial", 12, "bold"), bg="white", fg="#8B0000").pack()
        for _, row in top_saldo.iterrows():
           tk.Label(nova_janela, text=f"{row['Vencto.'].strftime('%d/%m/%Y')} - R$ {row['Saldo(R$)']:,.2f} | Cliente: {row['Cliente']} | Vendedor: {row['Vendedor']}", bg="white").pack()

        tk.Label(nova_janela, text="TOP 10 - MAIS RECENTES", font=("Arial", 12, "bold"), bg="white", fg="#8B0000").pack(pady=5)
        for _, row in top_venc.iterrows():
            tk.Label(nova_janela, text=f"{row['Vencto.'].strftime('%d/%m/%Y')} - R$ {row['Saldo(R$)']:,.2f} | Cliente: {row['Cliente']} | Vendedor: {row['Vendedor']}", bg="white").pack()

        # Exibe gráfico
        plt.figure(figsize=(10, 4))
        plt.bar(top_saldo['Vencto.'].dt.strftime('%d/%m'), top_saldo['Saldo(R$)'], color='red')
        plt.title('Top 10 Maiores Saldos')
        plt.ylabel('Valor (R$)')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    janela = tk.Toplevel()
    janela.title("Conversão e Análise de PDFs")
    janela.geometry("400x220")
    janela.configure(bg="white")

    tk.Label(janela, text="Data dos relatórios (dd/mm/aaaa):", bg="white", font=("Arial", 12)).pack(pady=10)
    entrada_data = tk.Entry(janela, font=("Arial", 12))
    entrada_data.pack(pady=5)
    tk.Button(janela, text="Converter e Analisar", font=("Arial", 12), bg="#8B0000", fg="white", command=converter_pdf_e_analisar).pack(pady=15)
