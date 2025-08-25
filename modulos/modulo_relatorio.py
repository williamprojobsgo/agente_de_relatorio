import tkinter as tk
from tkinter import messagebox
import threading
import time
import os
import shutil
import pyautogui
import pygetwindow as gw
from datetime import datetime

vendedores = ["Lidiane", "Ivanildo", "Edvania", "Rogerio", "Adonias", "Anderson", "Romario"]

# Coordenadas (ajuste conforme seu monitor)
botao_gerar = (683, 693)
campo_vencimento_de = (981, 246)
campo_vencimento_ate = (1162, 243)
campo_competencia_de = (558, 376)
campo_competencia_ate = (779, 364)
campo_status = (579, 586)
campo_vendedor = (814, 445)
ponto_fora = (700, 400)

pasta_download = os.path.expanduser('~/Downloads')

pausado = False
parar = False
vencimento_ate_input = None
status_label = None
btn_pdf = None

def fechar_janela_adobe():
    tempo_limite = time.time() + 15
    while time.time() < tempo_limite:
        janelas = gw.getWindowsWithTitle('Adobe')
        if janelas:
            janela_adobe = janelas[0]
            try:
                if not janela_adobe.isActive:
                    janela_adobe.activate()
                    time.sleep(1)
                janela_adobe.close()
                return
            except:
                pass
        time.sleep(1)

def executar_pdf():
    global pausado, parar
    parar = False
    pausado = False

    vencimento_ate = vencimento_ate_input.get().strip()
    try:
        datetime.strptime(vencimento_ate, "%d/%m/%Y")
    except ValueError:
        messagebox.showerror("Erro", "Data inválida. Use o formato dd/mm/aaaa.")
        return

    btn_pdf.config(state="disabled")
    messagebox.showinfo("Início", "Você tem 5 segundos para posicionar a tela.")
    time.sleep(5)

    data_pasta = vencimento_ate.replace('/', '-')
    pasta_destino = os.path.join(pasta_download, f"Relatorios_{data_pasta}")
    os.makedirs(pasta_destino, exist_ok=True)

    pyautogui.click(*campo_vencimento_de, clicks=3)
    pyautogui.write('01/01/2017')
    time.sleep(0.3)

    pyautogui.click(*campo_vencimento_ate, clicks=3)
    pyautogui.write(vencimento_ate)
    time.sleep(0.3)

    pyautogui.click(*campo_competencia_de, clicks=3)
    pyautogui.write('01/01/2017')
    time.sleep(0.3)

    pyautogui.click(*campo_competencia_ate, clicks=3)
    pyautogui.write(vencimento_ate)
    pyautogui.press('escape')
    time.sleep(0.3)

    pyautogui.click(*campo_status)
    time.sleep(0.3)
    pyautogui.write('Em aberto')
    pyautogui.press('enter')
    time.sleep(0.5)

    total = len(vendedores)
    for i, vendedor in enumerate(vendedores):
        if parar:
            status_label.config(text="❌ Automação resetada.")
            break

        while pausado:
            status_label.config(text="⏸️ Automação pausada...")
            time.sleep(0.5)
            if parar:
                status_label.config(text="❌ Automação resetada.")
                return

        status_label.config(text=f"🔄 Processando: {vendedor} ({i+1}/{total})")
        status_label.update()

        pyautogui.click(*campo_vendedor)
        time.sleep(0.2)
        pyautogui.hotkey('ctrl', 'a')
        pyautogui.press('backspace')
        pyautogui.write(vendedor)
        pyautogui.press('enter')
        time.sleep(0.3)

        pyautogui.click(*ponto_fora)
        time.sleep(0.3)
        pyautogui.click(*botao_gerar)

        fechar_janela_adobe()

        arquivo_pdf = None
        tentativas = 0
        while tentativas < 30:
            arquivos = [f for f in os.listdir(pasta_download) if f.lower().endswith('.pdf')]
            if arquivos:
                arquivos.sort(key=lambda f: os.path.getmtime(os.path.join(pasta_download, f)), reverse=True)
                arquivo_pdf = arquivos[0]
                caminho_origem = os.path.join(pasta_download, arquivo_pdf)
                if time.time() - os.path.getmtime(caminho_origem) < 30:
                    break
            time.sleep(1)
            tentativas += 1

        if arquivo_pdf:
            caminho_destino = os.path.join(pasta_destino, f"Relatorio_{vendedor}.pdf")
            try:
                shutil.move(caminho_origem, caminho_destino)
            except Exception as e:
                print(f"Erro ao mover o arquivo: {e}")

        else:
            print(f"Nenhum PDF recente encontrado para {vendedor}.")
        time.sleep(0.5)

    if not parar:
        status_label.config(text="✅ Todos os relatórios foram processados.")
        messagebox.showinfo("Concluído", f"Relatórios salvos em:\n{pasta_destino}")

    btn_pdf.config(state="normal")

def abrir_janela_relatorio():
    global vencimento_ate_input, status_label, btn_pdf, janela

    janela = tk.Tk()
    janela.title("Automação de Relatórios PDF")
    janela.geometry("450x350")
    janela.configure(bg="white")

    tk.Label(janela, text="📄 Automação de Relatórios PDF", font=("Arial", 14, "bold"), bg="white").pack(pady=15)

    frame_data = tk.Frame(janela, bg="white")
    frame_data.pack()
    tk.Label(frame_data, text="Vencimento até (dd/mm/aaaa):", font=("Arial", 12), bg="white").pack(side="left", padx=5)
    vencimento_ate_input = tk.Entry(frame_data, font=("Arial", 12), width=15)
    vencimento_ate_input.pack(side="left", padx=5)

    btn_pdf = tk.Button(janela, text="▶ Gerar PDF", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=lambda: threading.Thread(target=executar_pdf).start())
    btn_pdf.pack(pady=20)

    tk.Button(janela, text="⏸️ Pausar", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=lambda: set_pausado(True)).pack(pady=5)
    tk.Button(janela, text="▶ Continuar", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=lambda: set_pausado(False)).pack(pady=5)
    tk.Button(janela, text="🔄 Resetar", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=resetar_automacao).pack(pady=5)

    status_label = tk.Label(janela, text="", font=("Arial", 10), bg="white")
    status_label.pack(pady=10)

    janela.mainloop()

def set_pausado(valor):
    global pausado
    pausado = valor

def resetar_automacao():
    global parar, pausado
    parar = True
    pausado = False
