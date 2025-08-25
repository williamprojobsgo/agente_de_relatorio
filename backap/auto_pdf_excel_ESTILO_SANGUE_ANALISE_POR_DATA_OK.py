
import tkinter as tk
from tkinter import messagebox
import os
import pandas as pd
import datetime

# Janela principal
janela = tk.Tk()
janela.title("Automação de Relatórios PDF/Excel")
janela.geometry("440x480")
janela.configure(bg="white")

VERMELHO_SANGUE = "#8B0000"
BRANCO = "white"

# Campo de data
tk.Label(janela, text="📄 Automação de Relatórios PDF/Excel", font=("Arial", 14, "bold"), fg=VERMELHO_SANGUE, bg="white").pack(pady=10)
tk.Label(janela, text="Vencimento até (dd/mm/aaaa):", font=("Arial", 12, "bold"), fg=VERMELHO_SANGUE, bg="white").pack()
vencimento_ate_input = tk.Entry(janela, font=("Arial", 12), width=20)
vencimento_ate_input.pack(pady=5)

# Função corrigida
def analisar_excel():
    vencimento_ate = vencimento_ate_input.get().strip()
    if not vencimento_ate:
        messagebox.showerror("Erro", "Digite a data no formato dd/mm/aaaa.")
        return
    try:
        data_formatada = datetime.datetime.strptime(vencimento_ate, "%d/%m/%Y").strftime("%d-%m-%Y")
        caminho_excel = fr"C:\Users\William\Downloads\Relatorios_{data_formatada}\Relatorio_Excel_{data_formatada}.xlsx"

        if not os.path.exists(caminho_excel):
            messagebox.showerror("Erro", f"Arquivo Excel não encontrado:\n{caminho_excel}")
            return

        # Lê a primeira aba disponível
        df = pd.read_excel(caminho_excel, sheet_name=0)
        top_devedores = df.sort_values(by='Valor Devido', ascending=False).head(10)
        ultimos_devedores = df.sort_values(by='Data', ascending=False).head(10)

        msg = "🔟 TOP 10 MAIORES DÍVIDAS:\n" + top_devedores.to_string(index=False) + "\n\n"
        msg += "📅 ÚLTIMOS 10 DEVEDORES:\n" + ultimos_devedores.to_string(index=False)
        messagebox.showinfo("Análise Completa", msg)
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao analisar Excel:\n{str(e)}")

# Botões principais
tk.Button(janela, text="📊 Analisar Excel", bg=VERMELHO_SANGUE, fg=BRANCO, font=("Arial", 12, "bold"), command=analisar_excel).pack(pady=10)

# Controles (Exemplo visual)
frame_controles = tk.Frame(janela, bg="white")
frame_controles.pack(pady=15)

for nome, emoji in [("⏸ Pausar", "Pausar"), ("▶ Continuar", "Continuar"), ("🧹 Resetar", "Resetar")]:
    sub = tk.Frame(frame_controles, bg="white")
    tk.Label(sub, text=nome, fg=VERMELHO_SANGUE, bg="white", font=("Arial", 10)).pack()
    tk.Button(sub, text=emoji, bg=VERMELHO_SANGUE, fg=BRANCO, font=("Arial", 12), width=10).pack()
    sub.pack(side="left", padx=10)

janela.mainloop()
