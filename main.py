import tkinter as tk
from modulos.modulo_relatorio import abrir_janela_relatorio
from modulos.modulo_analise import abrir_janela_analise
from modulos.modulo_whatssapmenseger import contactar_clientes_csv

def main():
    root = tk.Tk()
    root.title("Painel Principal - Extra Carne")
    root.geometry("420x350")
    root.configure(bg="white")

    fonte = ("Arial", 12, "bold")
    cor_fundo = "white"
    cor_botao = "#8B0000"
    cor_letra = "white"

    tk.Label(root, text="Menu Principal", font=("Arial", 14, "bold"), bg=cor_fundo).pack(pady=15)

    # Botão para gerar PDF
    tk.Button(root, text="📝 Gerar Relatórios PDF", font=fonte, bg=cor_botao, fg=cor_letra,
              command=abrir_janela_relatorio).pack(pady=8)

    # Botão para Conversão + Análise (PDF -> CSV -> Análise)
    tk.Button(root, text="📄 Converter e Analisar PDF", font=fonte, bg=cor_botao, fg=cor_letra,
              command=abrir_janela_analise).pack(pady=8)

    # Botão para contactar cliente via WhatsApp (buscando CSV consolidado)
    tk.Button(root, text="📱 Contactar Cliente", font=fonte, bg=cor_botao, fg=cor_letra,
              command=lambda: contactar_clientes_csv(
                  r"C:\Users\William\Desktop\pessoal\agente_de_relatorio\csv\relatorio_consolidado.csv")
    ).pack(pady=8)

    root.mainloop()

if __name__ == "__main__":
    main()
