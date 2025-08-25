import pandas as pd
import pywhatkit
import tkinter as tk
from tkinter import simpledialog, messagebox
from datetime import datetime

def saudacao():
    hora = datetime.now().hour
    if 5 <= hora < 12:
        return "Bom dia"
    elif 12 <= hora < 18:
        return "Boa tarde"
    else:
        return "Boa noite"

def contactar_clientes_csv(arquivo_csv):
    df = pd.read_csv(arquivo_csv, sep=";")
    # Converter saldo para float
    df['Saldo'] = df['Saldo'].astype(str).replace('[R$ ]', '', regex=True).str.replace('.', '').str.replace(',', '.').astype(float)
    # Agrupar por cliente e filtrar quem deve
    devedores = (
        df.groupby('Cliente')
        .agg(total_notas=('Saldo', 'count'), total_devido=('Saldo', 'sum'))
        .reset_index()
        .query("total_devido > 0")
    )
    for _, row in devedores.iterrows():
        nome = row['Cliente']
        notas = row['total_notas']
        saldo = row['total_devido']
        root = tk.Tk(); root.withdraw()
        telefone = simpledialog.askstring("Telefone", f"Digite o telefone do cliente {nome} (apenas números com DDD):")
        if not telefone:
            continue
        msg = (
            f"{saudacao()}, {nome}, aqui é o William do financeiro da Extra Carne.\n"
            f"Você possui {notas} títulos em aberto, totalizando R$ {saldo:,.2f}.\n"
            "Gostaria que envie seu boleto? Digite sim ou não.\n"
            "Caso precise de ajuda ou tenha dúvidas, estou à disposição."
        )
        try:
            pywhatkit.sendwhatmsg_instantly(f"+55{telefone}", msg, 10, True, 2)
            messagebox.showinfo("WhatsApp", f"Mensagem agendada para {nome} ({telefone})!")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível abrir WhatsApp para {nome}.\nErro: {e}")
