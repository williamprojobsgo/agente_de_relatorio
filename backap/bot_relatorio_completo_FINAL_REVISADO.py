
# BOT RELATÓRIO COMPLETO FINAL
# Requisitos: pandas, tkinter, os, webbrowser
# Certifique-se de que o arquivo Relatorio_Excel_25-07-2025.xlsx esteja no mesmo diretório deste script.

import tkinter as tk
from tkinter import messagebox
import pandas as pd
import os
import webbrowser

# Cores e estilos
VERMELHO_SANGUE = "#8B0000"
BRANCO = "white"

# Janela principal
janela = tk.Tk()
janela.title("Bot Relatório de Débitos")
janela.configure(bg=BRANCO)
janela.geometry("800x600")

# Entrada de data
tk.Label(janela, text="Data (dd/mm/aaaa):", fg=VERMELHO_SANGUE, bg=BRANCO, font=("Arial", 12)).pack(pady=10)
entrada_data = tk.Entry(janela, font=("Arial", 12))
entrada_data.pack(pady=5)

# Área de exibição do resultado
texto_resultado = tk.Text(janela, height=20, width=100, wrap=tk.WORD, bg="#f8f8f8", font=("Courier", 10))
texto_resultado.pack(padx=10, pady=10)

# Função de análise
def analisar():
    texto_resultado.delete("1.0", tk.END)
    data_input = entrada_data.get().strip()
    if not data_input:
        messagebox.showerror("Erro", "Informe a data no formato dd/mm/aaaa")
        return

    try:
        data_formatada = pd.to_datetime(data_input, dayfirst=True).strftime("%d-%m-%Y")
    except:
        messagebox.showerror("Erro", "Data inválida")
        return

    caminho_excel = f"Relatorio_Excel_{data_formatada}.xlsx"
    if not os.path.exists(caminho_excel):
        messagebox.showerror("Erro", f"Arquivo não encontrado: {caminho_excel}")
        return

    try:
        xls = pd.ExcelFile(caminho_excel)
        relatorios_top10 = {}

        for nome in xls.sheet_names:
            df = xls.parse(nome)
            df.columns = df.columns.str.strip().str.lower()
            valor_col = next((col for col in df.columns if "valor" in col), None)
            if valor_col and not df.empty:
                df[valor_col] = (
                    df[valor_col]
                    .astype(str)
                    .str.replace("R$", "")
                    .str.replace(".", "")
                    .str.replace(",", ".")
                )
                df[valor_col] = pd.to_numeric(df[valor_col], errors="coerce")
                df = df.dropna(subset=[valor_col])
                df_sorted = df.sort_values(by=valor_col, ascending=False)
                top10 = df_sorted.head(10)[valor_col].reset_index(drop=True)
                relatorios_top10[nome] = top10

        if not relatorios_top10:
            texto_resultado.insert(tk.END, "Nenhum dado encontrado nas planilhas.")
            return

        for vendedor, valores in relatorios_top10.items():
            texto_resultado.insert(tk.END, f"🔴 {vendedor.upper()}\n")
            for i, v in enumerate(valores, start=1):
                texto_resultado.insert(tk.END, f"{i:2d} - R$ {v:,.2f}
")
            texto_resultado.insert(tk.END, "
")

    except Exception as e:
        messagebox.showerror("Erro", str(e))


# Função de WhatsApp
def contactar():
    numero = tk.simpledialog.askstring("Contato", "Digite o número de celular com DDD (somente números):")
    if numero:
        link = f"https://wa.me/55{numero}"
        webbrowser.open(link)


# Botões principais
frame_botoes = tk.Frame(janela, bg=BRANCO)
frame_botoes.pack(pady=10)

btn_analisar = tk.Button(frame_botoes, text="📊 Analisar", bg=VERMELHO_SANGUE, fg=BRANCO, font=("Arial", 12), command=analisar)
btn_analisar.grid(row=0, column=0, padx=10)

btn_whatsapp = tk.Button(frame_botoes, text="📱 Contactar Cliente", bg=VERMELHO_SANGUE, fg=BRANCO, font=("Arial", 12), command=contactar)
btn_whatsapp.grid(row=0, column=1, padx=10)

# Iniciar o app
janela.mainloop()
