import tkinter as tk
from navegacao import trocar_tela
from tela_venda import TelaVenda
from tela_listagem_produto import TelaListagemProdutos
from gui.tela_relatorio_vendas import TelaRelatorioVendas

class TelaInicialVenda(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)

        tk.Label(self, text="Módulo de Vendas", font=("Arial", 16, "bold")).pack(pady=20)

        tk.Button(self, text="Efetuar Venda", width=25,
                  command=lambda: trocar_tela(self.master, TelaVenda)).pack(pady=5)

        tk.Button(self, text="Relatório de Vendas", width=25,
                  command=lambda: trocar_tela(self.master, TelaRelatorioVendas)).pack(pady=5)

        tk.Button(self, text="Voltar",
                  command=self.voltar_tela_inicial).pack(pady=10)

    def voltar_tela_inicial(self):
        from tela_inicial import TelaInicial
        trocar_tela(self.master, TelaInicial)

        #tk.Button(self, text="Sair", width=25, command=self.master.quit).pack(pady=20)
