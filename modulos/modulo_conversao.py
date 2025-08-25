import tkinter as tk
from tkinter import messagebox
import os
import pdfplumber
import pandas as pd
from datetime import datetime
import re

def abrir_janela_conversao():
    def converter_pdf_para_csv():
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
                # Extrair nome do vendedor do nome do arquivo
                match = re.search(r"Relatorio_(.+)\.pdf", arquivo, re.IGNORECASE)
                vendedor = match.group(1) if match else "Desconhecido"
                with pdfplumber.open(os.path.join(pasta_origem, arquivo)) as pdf:
                    for pagina in pdf.pages:
                        texto = pagina.extract_text()
                        if texto:
                            for linha in texto.splitlines():
                                partes = linha.split()
                                # Tente ajustar a lógica para suas tabelas, exemplo:
                                # Cliente é partes[5], Vencto é partes[9], Saldo é partes[14]
                                if len(partes) >= 15 and re.match(r'\d+/\d+/\d+', partes[9]):
                                    try:
                                        cliente = partes[5]
                                        vencto = datetime.strptime(partes[9], "%d/%m/%y")
                                        saldo = float(partes[14].replace(".", "").replace(",", "."))
                                        todos_dados.append({
                                            "Cliente": cliente,
                                            "Vendedor": vendedor,
                                            "Vencto.": vencto.strftime("%Y-%m-%d"),
                                            "Saldo(R$)": saldo
                                        })
                                    except Exception as e:
                                        continue

        if not todos_dados:
            messagebox.showinfo("Aviso", "Nenhum dado válido foi encontrado.")
            return

        df = pd.DataFrame(todos_dados)
        caminho_saida = os.path.join(pasta_destino, "relatorio_consolidado.csv")
        df.to_csv(caminho_saida, index=False, sep=';')
        messagebox.showinfo("Sucesso", f"CSV gerado em:\n{caminho_saida}")

    janela = tk.Toplevel()
    janela.title("Conversor de PDFs para CSV")
    janela.geometry("400x200")
    janela.configure(bg="white")

    tk.Label(janela, text="Data dos relatórios (dd/mm/aaaa):", bg="white", font=("Arial", 12)).pack(pady=10)
    entrada_data = tk.Entry(janela, font=("Arial", 12))
    entrada_data.pack(pady=5)
    tk.Button(janela, text="Converter", font=("Arial", 12), bg="#8B0000", fg="white", command=converter_pdf_para_csv).pack(pady=15)
