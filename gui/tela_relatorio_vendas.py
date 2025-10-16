import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


class TelaRelatorioVendas(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)

        self.conn = sqlite3.connect("loja.db")
        self.cursor = self.conn.cursor()

        # --- Título ---
        tk.Label(self, text="Relatório de Vendas", font=("Arial", 14, "bold")).pack(pady=10)

        # --- Treeview de Vendas ---
        colunas_vendas = ("id", "cliente", "data", "pagamento", "total")
        self.tree_vendas = ttk.Treeview(self, columns=colunas_vendas, show="headings", height=8)

        self.tree_vendas.heading("id", text="ID")
        self.tree_vendas.heading("cliente", text="Cliente")
        self.tree_vendas.heading("data", text="Data")
        self.tree_vendas.heading("pagamento", text="Pagamento")
        self.tree_vendas.heading("total", text="Total")

        self.tree_vendas.column("id", width=50)
        self.tree_vendas.column("cliente", width=150)
        self.tree_vendas.column("data", width=150)
        self.tree_vendas.column("pagamento", width=100)
        self.tree_vendas.column("total", width=100)

        self.tree_vendas.pack(pady=10, fill="x")
        self.tree_vendas.bind("<<TreeviewSelect>>", self.mostrar_itens_venda)

        # --- Treeview de Itens da Venda ---
        tk.Label(self, text="Itens da Venda", font=("Arial", 12, "bold")).pack(pady=5)

        colunas_itens = ("produto", "quantidade", "preco", "subtotal")
        self.tree_itens = ttk.Treeview(self, columns=colunas_itens, show="headings", height=6)

        self.tree_itens.heading("produto", text="Produto")
        self.tree_itens.heading("quantidade", text="Qtd")
        self.tree_itens.heading("preco", text="Preço Unitário")
        self.tree_itens.heading("subtotal", text="Subtotal")

        self.tree_itens.column("produto", width=180)
        self.tree_itens.column("quantidade", width=60)
        self.tree_itens.column("preco", width=100)
        self.tree_itens.column("subtotal", width=100)

        self.tree_itens.pack(pady=5, fill="x")

        # --- Botão Voltar ---
        tk.Button(self, text="Voltar", command=self.voltar).pack(pady=10)

        # Carregar vendas no início
        self.carregar_vendas()

    def carregar_vendas(self):
        """Carrega as vendas do banco"""
        for item in self.tree_vendas.get_children():
            self.tree_vendas.delete(item)

        self.cursor.execute("""
            SELECT v.id, c.nome, v.data, v.forma_pagamento, v.valor_total
            FROM vendas v
            JOIN clientes c ON v.cliente_id = c.id
        """)
        vendas = self.cursor.fetchall()

        for venda in vendas:
            self.tree_vendas.insert("", tk.END, values=venda)

    def mostrar_itens_venda(self, event):
        """Exibe os itens da venda selecionada"""
        selecionado = self.tree_vendas.selection()
        if not selecionado:
            return

        item = self.tree_vendas.item(selecionado)
        venda_id = item["values"][0]

        for i in self.tree_itens.get_children():
            self.tree_itens.delete(i)

        self.cursor.execute("""
            SELECT p.nome_produto, i.quantidade, i.preco_unitario, i.subtotal
            FROM itens_venda i
            JOIN produtos p ON i.produto_id = p.id
            WHERE i.venda_id = ?
        """, (venda_id,))
        itens = self.cursor.fetchall()

        for it in itens:
            self.tree_itens.insert("", tk.END, values=it)

    def voltar(self):
        from tela_inicial_venda import TelaInicialVenda
        from navegacao import trocar_tela
        trocar_tela(self.master, TelaInicialVenda)
