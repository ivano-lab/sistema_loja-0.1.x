import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


class TelaVenda(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)

        # Conexão
        self.conn = sqlite3.connect("loja.db")
        self.cursor = self.conn.cursor()

        self.itens = []  # itens da venda em memória
        self.total = 0.0
        self.produtos = {}
        self.clientes = {}

        # --- Título ---
        tk.Label(self, text="Efetuar Venda", font=("Arial", 14, "bold")).pack(pady=10)

        # Cliente
        tk.Label(self, text="Cliente:").pack()
        self.combo_clientes = ttk.Combobox(self, state="readonly", width=40)
        self.combo_clientes.pack(pady=5)
        self.carregar_clientes()

        # Forma de pagamento
        tk.Label(self, text="Forma de Pagamento:").pack()
        self.combo_pagamento = ttk.Combobox(
            self, values=["Dinheiro", "Cartão", "Pix"], state="readonly"
        )
        self.combo_pagamento.current(0)
        self.combo_pagamento.pack(pady=5)

        # Produtos
        tk.Label(self, text="Produtos:").pack()
        self.lista_produtos = tk.Listbox(self, height=8, width=60)
        self.lista_produtos.pack(pady=5)
        self.carregar_produtos()

        # Quantidade
        tk.Label(self, text="Quantidade:").pack()
        self.entry_quantidade = tk.Entry(self)
        self.entry_quantidade.pack(pady=5)

        # Botão adicionar
        tk.Button(self, text="Adicionar Item", command=self.adicionar_item).pack(pady=5)

        # Treeview para itens já adicionados
        colunas = ("produto", "quantidade", "preco", "subtotal")
        self.tree = ttk.Treeview(self, columns=colunas, show="headings", height=6)
        self.tree.heading("produto", text="Produto")
        self.tree.heading("quantidade", text="Qtd")
        self.tree.heading("preco", text="Preço Unitário")
        self.tree.heading("subtotal", text="Subtotal")

        self.tree.column("produto", width=200)
        self.tree.column("quantidade", width=60)
        self.tree.column("preco", width=100)
        self.tree.column("subtotal", width=100)
        self.tree.pack(pady=5)

        # Total
        self.total_label = tk.Label(self, text="Total: R$ 0,00", font=("Arial", 12, "bold"))
        self.total_label.pack(pady=5)

        # Botão finalizar
        tk.Button(self, text="Finalizar Venda", command=self.finalizar_venda).pack(pady=10)

    def carregar_clientes(self):
        self.cursor.execute("SELECT id, nome FROM clientes")
        clientes = self.cursor.fetchall()
        self.clientes = {f"{c[1]} (ID:{c[0]})": c[0] for c in clientes}
        self.combo_clientes["values"] = list(self.clientes.keys())
        if clientes:
            self.combo_clientes.current(0)

    def carregar_produtos(self):
        self.cursor.execute("SELECT id, nome_produto, preco_venda, estoque FROM produtos")
        produtos = self.cursor.fetchall()
        self.produtos = {
            f"{p[1]} - R$ {p[2]:.2f} | Estoque: {p[3]} (ID:{p[0]})": {
                "id": p[0],
                "nome": p[1],
                "preco": p[2],
                "estoque": p[3],
            }
            for p in produtos
        }
        self.lista_produtos.delete(0, tk.END)
        for key in self.produtos.keys():
            self.lista_produtos.insert(tk.END, key)

    def adicionar_item(self):
        produto_str = self.lista_produtos.get(tk.ACTIVE)
        if not produto_str:
            messagebox.showerror("Erro", "Selecione um produto")
            return

        try:
            quantidade = int(self.entry_quantidade.get())
        except ValueError:
            messagebox.showerror("Erro", "Quantidade inválida")
            return

        produto = self.produtos[produto_str]
        if quantidade > produto["estoque"]:
            messagebox.showerror("Erro", "Estoque insuficiente")
            return

        subtotal = produto["preco"] * quantidade
        self.itens.append((produto["id"], quantidade, produto["preco"], subtotal))

        self.tree.insert(
            "", tk.END,
            values=(produto["nome"], quantidade, f"R$ {produto['preco']:.2f}", f"R$ {subtotal:.2f}")
        )

        self.total += subtotal
        self.total_label.config(text=f"Total: R$ {self.total:.2f}")
        self.entry_quantidade.delete(0, tk.END)

    def finalizar_venda(self):
        cliente_str = self.combo_clientes.get()
        if not cliente_str:
            messagebox.showerror("Erro", "Selecione um cliente")
            return
        cliente_id = self.clientes[cliente_str]

        if not self.itens:
            messagebox.showerror("Erro", "Nenhum item adicionado")
            return

        forma_pagamento = self.combo_pagamento.get()
        data_venda = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        # Salva venda
        self.cursor.execute(
            "INSERT INTO vendas (cliente_id, data, forma_pagamento, valor_total) VALUES (?, ?, ?, ?)",
            (cliente_id, data_venda, forma_pagamento, self.total)
        )
        venda_id = self.cursor.lastrowid

        # Salva itens
        for produto_id, quantidade, preco, subtotal in self.itens:
            self.cursor.execute(
                "INSERT INTO itens_venda (venda_id, produto_id, quantidade, preco_unitario, subtotal) VALUES (?, ?, ?, ?, ?)",
                (venda_id, produto_id, quantidade, preco, subtotal)
            )
            # Atualiza estoque
            self.cursor.execute("UPDATE produtos SET estoque=estoque-? WHERE id=?", (quantidade, produto_id))

        self.conn.commit()

        messagebox.showinfo("Sucesso", f"Venda registrada! Total: R$ {self.total:.2f}")

        # Limpa tela
        self.itens.clear()
        self.tree.delete(*self.tree.get_children())
        self.total = 0
        self.total_label.config(text="Total: R$ 0,00")
        self.entry_quantidade.delete(0, tk.END)
        self.lista_produtos.selection_clear(0, tk.END)
        self.carregar_produtos()
