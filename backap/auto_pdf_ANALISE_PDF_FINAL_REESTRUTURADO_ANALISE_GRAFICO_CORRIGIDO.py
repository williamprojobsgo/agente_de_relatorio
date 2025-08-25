import tkinter as tk
from tkinter import simpledialog
import webbrowser
import pandas as pd

# === FUNÇÕES DE ANÁLISE E WHATSAPP ===

def analisar_excel():
    data_input = vencimento_ate_input.get().strip()
    try:
        data_formatada = datetime.strptime(data_input, "%d/%m/%Y").strftime("%d-%m-%Y")
    except ValueError:
        messagebox.showerror("Erro", "Formato de data inválido. Use dd/mm/aaaa.")
        return

    pasta_relatorios = os.path.join(pasta_download, f"Relatorios_{data_formatada}")
    if not os.path.exists(pasta_relatorios):
        messagebox.showerror("Erro", f"Pasta não encontrada: {pasta_relatorios}")
        messagebox.showerror("Erro", f"Pasta não encontrada: {pasta_relatorios}")
        return

    vendedores = ["Lidiane", "Ivanildo", "Edvania", "Rogerio", "Adonias", "Anderson", "Romario"]
    resultados = []
    for vendedor in vendedores:
        caminho_pdf = os.path.join(pasta_relatorios, f"Relatorio_{vendedor}.pdf")
        if not os.path.isfile(caminho_pdf):
            continue
        
        try:
            texto = ""
            with pdfplumber.open(caminho_pdf) as pdf:
                for pagina in pdf.pages:
                    pagina_texto = pagina.extract_text()
                    if pagina_texto:
                        texto += pagina_texto + "\n"

            linhas = texto.splitlines()
            valores = []
            for linha in linhas:
                partes = linha.split()
                for p in partes:
                    p_limpo = p.replace('.', '').replace(',', '.')
                    try:
                        valor = float(p_limpo)
                        valores.append(valor)
                    except:
                        continue
            maiores = sorted(valores, reverse=True)[:10]
            resultados.append((vendedor, maiores))
        except Exception as e:
            print(f"Erro ao processar {vendedor}: {e}")

        except Exception as e:
            print(f"Erro ao processar {vendedor}: {e}")

    if not resultados:
        messagebox.showinfo("Resultado", "Nenhum dado encontrado nos PDFs.")
        return

    nova_janela = tk.Toplevel(janela)
    nova_janela.title("Top 10 Débitos por Vendedor")
    nova_janela.geometry("800x500")
    nova_janela.configure(bg="white")

    frame_maiores = tk.Frame(nova_janela, bg="white")
    frame_maiores.pack(side="left", padx=20, fill="both", expand=True)
    frame_recentes = tk.Frame(nova_janela, bg="white")
    frame_recentes.pack(side="right", padx=20, fill="both", expand=True)

    for vendedor, top10 in resultados:
        tk.Label(frame_maiores, text=f"📌 {vendedor} - Maiores Valores", font=("Arial", 11, "bold"), fg="#8B0000", bg="white").pack()
        for i, valor in enumerate(top10, start=1):
            tk.Label(frame_maiores, text=f"{i:02d}. R$ {valor:,.2f}", font=("Arial", 10), bg="white").pack()

    # Simular dados para 10 mais recentes (ordenação futura)
    for vendedor, top10 in resultados:
        recentes = sorted(top10)[:10]
        tk.Label(frame_recentes, text=f"📌 {vendedor} - Mais Recentes (simulado)", font=("Arial", 11, "bold"), fg="#8B0000", bg="white").pack()
        for i, valor in enumerate(recentes, start=1):
            tk.Label(frame_recentes, text=f"{i:02d}. R$ {valor:,.2f}", font=("Arial", 10), bg="white").pack()
    nova_janela.title("Top 10 Débitos por Vendedor")
    nova_janela.geometry("400x500")
    nova_janela.configure(bg="white")

    for vendedor, top10 in resultados:
        tk.Label(nova_janela, text=f"📌 {vendedor}", font=("Arial", 11, "bold"), fg="#8B0000", bg="white").pack()
        for i, valor in enumerate(top10, start=1):
            tk.Label(nova_janela, text=f"{i:02d}. R$ {valor:,.2f}", font=("Arial", 10), bg="white").pack()


def contactar_cliente():
    codigo = simpledialog.askstring("Código", "Digite o código do cliente:")
    numero = simpledialog.askstring("Celular", "Digite o número do cliente (com DDD):")
    if codigo and numero:
        link = f"https://wa.me/55{numero.strip()}?text=Olá! Há um débito pendente referente ao seu código {codigo}. Por favor, entre em contato conosco."
        webbrowser.open(link)
from tkinter import messagebox
import pyautogui
import time
import os
import shutil
import threading
from datetime import datetime
import pygetwindow as gw
import pdfplumber
from openpyxl import Workbook

# Lista de vendedores
vendedores = ["Lidiane", "Ivanildo", "Edvania", "Rogerio", "Adonias", "Anderson", "Romario"]

# Coordenadas da interface
botao_gerar_excel = (900, 700)  # Exemplo - ajuste conforme necessário
campo_vencimento_de = (981, 246)
campo_vencimento_ate = (1162, 243)
campo_competencia_de = (558, 376)
campo_competencia_ate = (779, 364)
campo_status = (579, 586)
campo_vendedor = (814, 445)
botao_gerar = (683, 693)
ponto_fora = (700, 400)

# Caminho padrão de download
pasta_download = os.path.expanduser('~/Downloads')

# Controle de execução
pausado = False
parar = False
vencimento_ate_input = None

def fechar_janela_adobe():
    print("⏳ Aguardando abertura da janela do Adobe...")
    tempo_limite = time.time() + 15
    janela_adobe = None
    while time.time() < tempo_limite:
        janelas = gw.getWindowsWithTitle('Adobe')
        if janelas:
            janela_adobe = janelas[0]
            try:
                if not janela_adobe.isActive:
                    janela_adobe.activate()
                    time.sleep(1)
                janela_adobe.close()
                print("✅ Janela do Adobe fechada com sucesso.")
                return
            except Exception as e:
                print(f"⚠️ Erro ao tentar fechar: {e}")
        time.sleep(1)
    print("⚠️ Não foi possível encontrar ou fechar a janela do Adobe.")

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
        janela.update()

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
                print(f"✅ Relatório salvo: {caminho_destino}")
            except Exception as e:
                print(f"❌ Erro ao mover o arquivo: {e}")
        else:
            print(f"❌ Nenhum PDF recente encontrado para {vendedor}.")
        time.sleep(0.5)

    if not parar:
        status_label.config(text="✅ Todos os relatórios foram processados.")
        messagebox.showinfo("Concluído", f"Relatórios salvos em:\n{pasta_destino}")
    btn_pdf.config(state="normal")

def executar_excel():
    vencimento_ate = vencimento_ate_input.get().strip()
    try:
        datetime.strptime(vencimento_ate, "%d/%m/%Y")
    except ValueError:
        messagebox.showerror("Erro", "Data inválida. Use o formato dd/mm/aaaa.")
        return

    btn_excel.config(state="disabled")
    data_pasta = vencimento_ate.replace('/', '-')
    pasta_relatorios = os.path.join(pasta_download, f"Relatorios_{data_pasta}")

    if not os.path.exists(pasta_relatorios):
        messagebox.showerror("Erro", f"Pasta não encontrada: {pasta_relatorios}")
        btn_excel.config(state="normal")
        return

    wb = Workbook()
    wb.remove(wb.active)

    algum_pdf_processado = False

    for vendedor in vendedores:
        nome_pdf = f"Relatorio_{vendedor}.pdf"
        caminho_pdf = os.path.join(pasta_relatorios, nome_pdf)

        if not os.path.exists(caminho_pdf):
            print(f"⚠️ Arquivo não encontrado: {caminho_pdf}")
            continue

        try:
            with pdfplumber.open(caminho_pdf) as pdf:
                texto = ""
                for pagina in pdf.pages:
                    pagina_texto = pagina.extract_text()
                    if pagina_texto:
                        texto += pagina_texto + "\n"

            aba = wb.create_sheet(title=vendedor[:31])
            linhas = texto.split('\n') if texto else ["(PDF vazio ou ilegível)"]

            for i, linha in enumerate(linhas, start=1):
                aba.cell(row=i, column=1, value=linha)

            print(f"✅ PDF de {vendedor} convertido com sucesso.")
            algum_pdf_processado = True

        except Exception as e:
            print(f"❌ Erro ao processar PDF de {vendedor}: {e}")

    if not algum_pdf_processado:
        messagebox.showerror("Erro", "Nenhum PDF pôde ser processado.")
        btn_excel.config(state="normal")
        return

    caminho_excel = os.path.join(pasta_relatorios, f"Relatorio_Excel_{data_pasta}.xlsx")
    try:
        wb.save(caminho_excel)
        messagebox.showinfo("Sucesso", f"Excel salvo em:\n{caminho_excel}")
        print(f"✅ Arquivo Excel salvo em: {caminho_excel}")
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao salvar Excel: {e}")
        print(f"❌ Erro ao salvar Excel: {e}")

    btn_excel.config(state="normal")

# Interface

def analisar_csv():
    data = entrada_data.get().strip()
    try:
        data_formatada = datetime.strptime(data, "%d/%m/%Y").strftime("%d-%m-%Y")
    except:
        messagebox.showerror("Erro", "Data inválida.")
        return

    pasta = os.path.expanduser(f"~/Downloads/Relatorios_{data_formatada}")
    if not os.path.exists(pasta):
        messagebox.showerror("Erro", f"Pasta não encontrada:\n{pasta}")
        return

    col_venc, col_saldo = [], []
    for arquivo in os.listdir(pasta):
        if arquivo.endswith(".pdf"):
            caminho = os.path.join(pasta, arquivo)
            with pdfplumber.open(caminho) as pdf:
                for pagina in pdf.pages:
                    texto = pagina.extract_text()
                    if texto:
                        for linha in texto.splitlines():
                            partes = linha.split()
                            if len(partes) >= 15:
                                try:
                                    data_str = partes[9]
                                    valor_str = partes[14]
                                    venc = datetime.strptime(data_str, "%d/%m/%y")
                                    saldo = float(valor_str.replace('.', '').replace(',', '.'))
                                    col_venc.append(venc)
                                    col_saldo.append(saldo)
                                except:
                                    continue

    if not col_venc:
        messagebox.showinfo("Aviso", "Nenhum dado encontrado.")
        return

    df = pd.DataFrame({"Vencimento": col_venc, "Saldo": col_saldo})
    top_saldo = df.sort_values(by="Saldo", ascending=False).head(10)
    top_venc = df.sort_values(by="Vencimento", ascending=False).head(10)

    nova_janela = tk.Toplevel(janela)
    nova_janela.title("Top 10 Débitos")
    nova_janela.configure(bg="white")
    tk.Label(nova_janela, text="TOP 10 - SALDO", font=("Arial", 12, "bold"), bg="white", fg="#8B0000").pack()
    for i, row in top_saldo.iterrows():
        tk.Label(nova_janela, text=f"{row['Vencimento'].strftime('%d/%m/%Y')} - R$ {row['Saldo']:,.2f}", bg="white").pack()

    tk.Label(nova_janela, text="TOP 10 - MAIS RECENTES", font=("Arial", 12, "bold"), bg="white", fg="#8B0000").pack(pady=5)
    for i, row in top_venc.iterrows():
        tk.Label(nova_janela, text=f"{row['Vencimento'].strftime('%d/%m/%Y')} - R$ {row['Saldo']:,.2f}", bg="white").pack()

    # Exibir gráfico após listar top 10
    import matplotlib.pyplot as plt
    plt.figure(figsize=(10, 4))
    plt.bar(top_saldo['Vencimento'].dt.strftime('%d/%m'), top_saldo['Saldo'], color='red')
    plt.title('Top 10 Maiores Saldos')
    plt.ylabel('Valor (R$)')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()
    plt.figure(figsize=(10, 4))
    plt.bar(top_saldo['Vencimento'].dt.strftime('%d/%m'), top_saldo['Saldo'], color='red')
    plt.title('Top 10 Maiores Saldos')
    plt.ylabel('Valor (R$)')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()
        tk.Label(nova_janela, text=f"{row['Vencimento'].strftime('%d/%m/%Y')} - R$ {row['Saldo']:,.2f}", bg="white").pack()

janela = tk.Tk()
janela.configure(bg="white")
janela.title("Automação de Relatórios")
janela.geometry("450x380")

tk.Label(janela, text="📄 Automação de Relatórios PDF/Excel", font=("Arial", 14)).pack(pady=10)

frame_data = tk.Frame(janela)
frame_data.pack()
tk.Label(frame_data, text="Vencimento até (dd/mm/aaaa):", font=("Arial", 10)).pack(side="left", padx=5)
vencimento_ate_input = tk.Entry(frame_data, font=("Arial", 11), width=12)
vencimento_ate_input.pack(side="left", padx=5)

btn_pdf = tk.Button(janela, text="▶ Gerar PDF", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=lambda: threading.Thread(target=executar_pdf).start())
btn_pdf.pack(pady=5)

btn_excel = tk.Button(janela, text="📘 Converter PDF p/ Excel", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=lambda: threading.Thread(target=executar_excel).start())
btn_excel.pack(pady=5)

btn_analisar = tk.Button(janela, text="📊 Analisar", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=analisar_csv)
btn_analisar.pack(pady=5)

btn_whats = tk.Button(janela, text="💬 Contactar Cliente", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=contactar_cliente)
btn_whats.pack(pady=5)

tk.Button(janela, text="⏸️ Pausar", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=lambda: globals().update({'pausado': True})).pack(pady=5)
tk.Button(janela, text="▶ Continuar", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=lambda: globals().update({'pausado': False})).pack(pady=5)
tk.Button(janela, text="🔄 Resetar", bg="#8B0000", fg="white", font=("Arial", 12, "bold"), command=lambda: globals().update({'parar': True, 'pausado': False})).pack(pady=5)

status_label = tk.Label(janela, text="", font=("Arial", 10))
status_label.pack(pady=10)

janela.mainloop()