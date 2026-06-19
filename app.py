import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import random
import hashlib
import datetime

# ========================= BANCO DE DADOS =========================
conn = sqlite3.connect("raizes.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT UNIQUE NOT NULL,
    senha TEXT NOT NULL,
    tipo TEXT NOT NULL DEFAULT 'cliente',
    pontos REAL DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS cardapio (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    preco REAL NOT NULL,
    promocao REAL DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS pedidos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT NOT NULL,
    canal TEXT NOT NULL,
    valor REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'em preparo'
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS estoque (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produto TEXT NOT NULL,
    quantidade INTEGER NOT NULL
)
""")

def resetar_pedidos():
    cursor.execute("DELETE FROM pedidos")
    conn.commit()

# ========================= TOKEN SIMPLIFICADO =========================
SECRET_KEY = "raizes_secret"


def gerar_token(usuario, tipo):
    tempo = datetime.datetime.utcnow().strftime("%Y%m%d%H%M%S")
    base = f"{usuario}:{tipo}:{tempo}:{SECRET_KEY}"
    token = hashlib.sha256(base.encode()).hexdigest()
    return token


def verificar_token(token):
    # Simples verificação de formato
    if len(token) == 64:
        return True
    else:
        messagebox.showerror("Sessão Inválida", "Token inválido ou expirado.")
        return False



# ========================= CLIENTE =========================
def abrir_cliente(usuario, token):
    if not verificar_token(token):
        return

    root = tk.Tk()
    root.title(f"Raízes do Nordeste - Cliente: {usuario}")
    root.geometry("1100x600")  # 🔽 janela mais compacta e equilibrada
    root.configure(bg="#f0f2f5")

    tk.Label(root, text=f"Bem-vindo, {usuario}", font=("Arial", 20, "bold"), bg="#f0f2f5").pack(pady=10)

    # ========================= ÁREA DE PRODUTOS =========================
    frame = tk.Frame(root, bg="white", bd=2, relief="groove")
    frame.pack(pady=10, padx=20, fill="x")

    tree = ttk.Treeview(frame, columns=("ID", "Nome", "Preço", "Promoção"), show="headings", height=8)
    for col in ("ID", "Nome", "Preço", "Promoção"):
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=150)
    tree.pack(fill="x")

    tk.Button(frame, text="Adicionar ao Carrinho", command=lambda: adicionar_ao_carrinho(),
              bg="#FF9800", fg="white", font=("Arial", 14, "bold")).pack(pady=10)

    # ========================= CARRINHO =========================
    carrinho = []
    carrinho_frame = tk.Frame(root, bg="white", bd=2, relief="groove")
    carrinho_frame.pack(side="left", padx=10, pady=10, fill="both", expand=True)

    tk.Label(carrinho_frame, text="🛒 Carrinho de Compras", font=("Arial", 16, "bold"), bg="white").pack(pady=5)

    # 🔽 reduzido para 4 linhas visíveis
    carrinho_tree = ttk.Treeview(carrinho_frame, columns=("Nome", "Qtd", "Total"), show="headings", height=4)
    for col in ("Nome", "Qtd", "Total"):
        carrinho_tree.heading(col, text=col)
        carrinho_tree.column(col, anchor="center", width=150)
    carrinho_tree.pack(pady=5, fill="x")

    total_label = tk.Label(carrinho_frame, text="Total do Carrinho: R$ 0.00",
                           font=("Arial", 16, "bold"), bg="white")
    total_label.pack(pady=5)

    def atualizar_total():
        total = sum(item[2] for item in carrinho)
        total_label.config(text=f"Total do Carrinho: R$ {total:.2f}")

    # ========================= BOTÃO DE PAGAMENTO =========================
    def realizar_pagamento():
        if not carrinho:
            messagebox.showwarning("Carrinho vazio", "Adicione itens antes de pagar!")
            return

        total = sum(item[2] for item in carrinho)
        canal = "app"
        status = "em preparo"

        cursor.execute("INSERT INTO pedidos (usuario, canal, valor, status) VALUES (?, ?, ?, ?)",
                       (usuario, canal, total, status))
        conn.commit()

        messagebox.showinfo("Pagamento realizado", f"Pedido confirmado!\nTotal: R$ {total:.2f}")
        carrinho.clear()
        carrinho_tree.delete(*carrinho_tree.get_children())
        atualizar_total()
        atualizar_status()

    tk.Button(carrinho_frame, text="💳 Realizar Pagamento", command=realizar_pagamento,
              bg="#4CAF50", fg="white", font=("Arial", 14, "bold")).pack(pady=10)

    # ========================= STATUS DE PEDIDOS =========================
    status_frame = tk.Frame(root, bg="white", bd=2, relief="groove")
    status_frame.pack(side="right", padx=10, pady=10, fill="both", expand=True)

    tk.Label(status_frame, text="📦 Status dos Pedidos", font=("Arial", 16, "bold"), bg="white").pack(pady=10)


    status_tree = ttk.Treeview(status_frame, columns=("ID", "Canal", "Valor", "Status"), show="headings", height=8)
    for col in ("ID", "Canal", "Valor", "Status"):
        status_tree.heading(col, text=col)
        status_tree.column(col, anchor="center", width=150)
    status_tree.pack(fill="both", expand=True)

    # ========================= FUNÇÕES =========================
    def atualizar_cardapio():
        tree.delete(*tree.get_children())
        cursor.execute("SELECT * FROM cardapio")
        for row in cursor.fetchall():
            tree.insert("", "end", values=row)

    def atualizar_status():
        status_tree.delete(*status_tree.get_children())
        cursor.execute("SELECT id, canal, valor, status FROM pedidos WHERE usuario=?", (usuario,))
        for row in cursor.fetchall():
            status_tree.insert("", "end", values=row)

    def adicionar_ao_carrinho():
        selecionado = tree.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um prato para adicionar!")
            return

        item = tree.item(selecionado[0])["values"]
        nome = item[1]

        try:
            preco = float(item[2]) - float(item[3])  # ✅ conversão correta
        except ValueError:
            messagebox.showerror("Erro", "Preço ou promoção inválidos!")
            return

        qtd_window = tk.Toplevel(root)
        qtd_window.title("Quantidade")
        tk.Label(qtd_window, text=f"Quantas unidades de {nome}?", font=("Arial", 14)).pack(pady=10)
        qtd_entry = tk.Entry(qtd_window, font=("Arial", 14))
        qtd_entry.pack(pady=5)

        def confirmar_qtd():
            try:
                qtd = int(qtd_entry.get())
                if qtd <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Erro", "Digite uma quantidade válida!")
                return

            total = preco * qtd
            carrinho.append((nome, qtd, total))
            carrinho_tree.insert("", "end", values=(nome, qtd, f"R$ {total:.2f}"))
            atualizar_total()
            qtd_window.destroy()

        tk.Button(qtd_window, text="Confirmar", command=confirmar_qtd,
                  bg="#4CAF50", fg="white", font=("Arial", 14, "bold")).pack(pady=10)

    atualizar_cardapio()
    atualizar_status()
    root.mainloop()



resetar_pedidos()



# ========================= ADMINISTRADOR =========================
def abrir_admin(token):
    if not verificar_token(token):
        return

    admin = tk.Tk()
    admin.title("Painel Administrativo - Raízes do Nordeste")
    admin.geometry("1000x700")
    admin.configure(bg="#f0f2f5")

    tk.Label(admin, text="Painel do Administrador", font=("Arial", 22, "bold"), bg="#f0f2f5").pack(pady=20)

    # ========================= GERENCIAR CARDÁPIO =========================
    def gerenciar_cardapio():
        janela = tk.Toplevel(admin)
        janela.title("Gerenciar Cardápio")
        janela.geometry("800x500")
        tk.Label(janela, text="Editar pratos, preços e promoções", font=("Arial", 16, "bold")).pack(pady=10)

        tree = ttk.Treeview(janela, columns=("ID", "Nome", "Preço", "Promoção"), show="headings")
        for col in ("ID", "Nome", "Preço", "Promoção"):
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=150)
        tree.pack(fill="x")

        def atualizar_cardapio():
            tree.delete(*tree.get_children())
            cursor.execute("SELECT * FROM cardapio")
            for row in cursor.fetchall():
                tree.insert("", "end", values=row)

        def editar_prato():
            selecionado = tree.selection()
            if not selecionado:
                messagebox.showwarning("Aviso", "Selecione um prato para editar!")
                return
            prato = tree.item(selecionado)["values"]
            editar = tk.Toplevel(janela)
            editar.title("Editar Prato")

            tk.Label(editar, text="Nome:").pack()
            nome_entry = tk.Entry(editar)
            nome_entry.insert(0, prato[1])
            nome_entry.pack()

            tk.Label(editar, text="Preço:").pack()
            preco_entry = tk.Entry(editar)
            preco_entry.insert(0, prato[2])
            preco_entry.pack()

            tk.Label(editar, text="Promoção:").pack()
            promo_entry = tk.Entry(editar)
            promo_entry.insert(0, prato[3])
            promo_entry.pack()

            def salvar_edicao():
                cursor.execute("UPDATE cardapio SET nome=?, preco=?, promocao=? WHERE id=?",
                               (nome_entry.get(), float(preco_entry.get()), float(promo_entry.get()), prato[0]))
                conn.commit()
                editar.destroy()
                atualizar_cardapio()
                messagebox.showinfo("Sucesso", "Prato atualizado com sucesso!")

            tk.Button(editar, text="Salvar", command=salvar_edicao, bg="#4CAF50", fg="white").pack(pady=10)

        def adicionar_prato():
            adicionar = tk.Toplevel(janela)
            adicionar.title("Adicionar Prato")

            tk.Label(adicionar, text="Nome:").pack()
            nome_entry = tk.Entry(adicionar)
            nome_entry.pack()

            tk.Label(adicionar, text="Preço:").pack()
            preco_entry = tk.Entry(adicionar)
            preco_entry.pack()

            tk.Label(adicionar, text="Promoção:").pack()
            promo_entry = tk.Entry(adicionar)
            promo_entry.pack()

            def salvar_novo():
                cursor.execute("INSERT INTO cardapio (nome, preco, promocao) VALUES (?, ?, ?)",
                               (nome_entry.get(), float(preco_entry.get()), float(promo_entry.get())))
                conn.commit()
                adicionar.destroy()
                atualizar_cardapio()
                messagebox.showinfo("Sucesso", "Prato adicionado com sucesso!")

            tk.Button(adicionar, text="Salvar", command=salvar_novo, bg="#2196F3", fg="white").pack(pady=10)

        tk.Button(janela, text="Adicionar Prato", command=adicionar_prato, bg="#2196F3", fg="white").pack(pady=5)
        tk.Button(janela, text="Editar Prato", command=editar_prato, bg="#FFC107", fg="black").pack(pady=5)
        atualizar_cardapio()

    # ========================= CONTROLE DE ESTOQUE =========================
    def controle_estoque():
        janela = tk.Toplevel(admin)
        janela.title("Controle de Estoque")
        janela.geometry("700x400")
        tk.Label(janela, text="Gerenciar produtos e quantidades", font=("Arial", 16, "bold")).pack(pady=10)

        tree = ttk.Treeview(janela, columns=("ID", "Produto", "Quantidade"), show="headings")
        for col in ("ID", "Produto", "Quantidade"):
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=150)
        tree.pack(fill="x")

        def atualizar_estoque():
            tree.delete(*tree.get_children())
            cursor.execute("SELECT * FROM estoque")
            for row in cursor.fetchall():
                tree.insert("", "end", values=row)

        def editar_estoque():
            selecionado = tree.selection()
            if not selecionado:
                messagebox.showwarning("Aviso", "Selecione um produto para editar!")
                return
            produto = tree.item(selecionado)["values"]
            editar = tk.Toplevel(janela)
            editar.title("Editar Estoque")

            tk.Label(editar, text="Produto:").pack()
            nome_entry = tk.Entry(editar)
            nome_entry.insert(0, produto[1])
            nome_entry.pack()

            tk.Label(editar, text="Quantidade:").pack()
            qtd_entry = tk.Entry(editar)
            qtd_entry.insert(0, produto[2])
            qtd_entry.pack()

            def salvar_edicao():
                cursor.execute("UPDATE estoque SET produto=?, quantidade=? WHERE id=?",
                               (nome_entry.get(), int(qtd_entry.get()), produto[0]))
                conn.commit()
                editar.destroy()
                atualizar_estoque()
                messagebox.showinfo("Sucesso", "Estoque atualizado com sucesso!")

            tk.Button(editar, text="Salvar", command=salvar_edicao, bg="#4CAF50", fg="white").pack(pady=10)

        def adicionar_produto():
            adicionar = tk.Toplevel(janela)
            adicionar.title("Adicionar Produto")

            tk.Label(adicionar, text="Produto:").pack()
            nome_entry = tk.Entry(adicionar)
            nome_entry.pack()

            tk.Label(adicionar, text="Quantidade:").pack()
            qtd_entry = tk.Entry(adicionar)
            qtd_entry.pack()

            def salvar_novo():
                cursor.execute("INSERT INTO estoque (produto, quantidade) VALUES (?, ?)",
                               (nome_entry.get(), int(qtd_entry.get())))
                conn.commit()
                adicionar.destroy()
                atualizar_estoque()
                messagebox.showinfo("Sucesso", "Produto adicionado com sucesso!")

            tk.Button(adicionar, text="Salvar", command=salvar_novo, bg="#2196F3", fg="white").pack(pady=10)

        tk.Button(janela, text="Adicionar Produto", command=adicionar_produto, bg="#2196F3", fg="white").pack(pady=5)
        tk.Button(janela, text="Editar Produto", command=editar_estoque, bg="#FFC107", fg="black").pack(pady=5)
        atualizar_estoque()

    # ========================= BOTÕES PRINCIPAIS =========================
    ttk.Button(admin, text="Gerenciar Cardápio", command=gerenciar_cardapio).pack(pady=5)
    ttk.Button(admin, text="Controle de Estoque", command=controle_estoque).pack(pady=5)

    admin.mainloop()


# ========================= LOGIN / CADASTRO =========================
def abrir_login():
    login_window = tk.Tk()
    login_window.title("Raízes do Nordeste - Login")
    login_window.geometry("600x400")
    login_window.configure(bg="#fff")

    tk.Label(login_window, text="Login Raízes do Nordeste", font=("Arial", 20, "bold"), bg="#fff").pack(pady=20)
    tk.Label(login_window, text="Usuário:", bg="#fff", font=("Arial", 14)).pack()
    usuario_entry = tk.Entry(login_window, font=("Arial", 14))
    usuario_entry.pack(pady=5)

    tk.Label(login_window, text="Senha:", bg="#fff", font=("Arial", 14)).pack()
    senha_entry = tk.Entry(login_window, show="*", font=("Arial", 14))
    senha_entry.pack(pady=5)

    def verificar_login():
        usuario = usuario_entry.get()
        senha = senha_entry.get()
        senha_hash = hashlib.sha256(senha.encode()).hexdigest()
        cursor.execute("SELECT tipo FROM usuarios WHERE usuario=? AND senha=?", (usuario, senha_hash))
        user = cursor.fetchone()
        if user:
            token = gerar_token(usuario, user[0])
            login_window.destroy()
            if user[0] == "admin":
                abrir_admin(token)
            else:
                abrir_cliente(usuario, token)
        else:
            messagebox.showerror("Erro", "Usuário ou senha inválidos!")

    # ========================= BOTÃO PARA ENTRAR COMO CLIENTE =========================
    def entrar_como_cliente():
        usuario = "cliente_demo"
        senha_hash = hashlib.sha256("123".encode()).hexdigest()

        # Cria o cliente demo se não existir
        cursor.execute("SELECT * FROM usuarios WHERE usuario=?", (usuario,))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO usuarios (usuario, senha, tipo) VALUES (?, ?, 'cliente')",
                           (usuario, senha_hash))
            conn.commit()

        token = gerar_token(usuario, "cliente")
        login_window.destroy()
        abrir_cliente(usuario, token)

    tk.Button(login_window, text="Entrar como Cliente",
              command=entrar_como_cliente,
              bg="#FF5722", fg="white", font=("Arial", 14, "bold"), width=20).pack(pady=10)

    def abrir_cadastro():
        cadastro = tk.Toplevel(login_window)
        cadastro.title("Cadastro - Administrador")
        tk.Label(cadastro, text="Usuário (Admin):").pack()
        novo_usuario = tk.Entry(cadastro)
        novo_usuario.pack()
        tk.Label(cadastro, text="Senha:").pack()
        nova_senha = tk.Entry(cadastro, show="*")
        nova_senha.pack()

        def salvar():
            senha_hash = hashlib.sha256(nova_senha.get().encode()).hexdigest()
            try:
                cursor.execute("INSERT INTO usuarios (usuario, senha, tipo) VALUES (?, ?, 'admin')",
                               (novo_usuario.get(), senha_hash))
                conn.commit()
                messagebox.showinfo("Sucesso", "Administrador cadastrado!")
                cadastro.destroy()
            except sqlite3.IntegrityError:
                messagebox.showerror("Erro", "Usuário já existe!")

        tk.Button(cadastro, text="Salvar", command=salvar).pack(pady=10)

    tk.Button(login_window, text="Entrar", command=verificar_login,
              bg="#4CAF50", fg="white", font=("Arial", 14, "bold"), width=15).pack(pady=10)
    tk.Button(login_window, text="Cadastrar Admin", command=abrir_cadastro,
              bg="#2196F3", fg="white", font=("Arial", 14, "bold"), width=15).pack(pady=10)

    login_window.mainloop()


# ========================= USUÁRIO PADRÃO E CARDÁPIO =========================
cursor.execute("SELECT * FROM usuarios WHERE tipo='admin'")
if not cursor.fetchone():
    senha_hash = hashlib.sha256("admin".encode()).hexdigest()
    cursor.execute("INSERT INTO usuarios (usuario, senha, tipo) VALUES ('admin', ?, 'admin')", (senha_hash,))
    conn.commit()

cursor.execute("SELECT COUNT(*) FROM cardapio")
if cursor.fetchone()[0] == 0:
    pratos_iniciais = [
        ("Baião de Dois Nordestino", 25.00, 5.00),
        ("Carne de Sol com Macaxeira", 30.00, 0.00),
        ("Moqueca de Camarão", 45.00, 10.00),
        ("Cuscuz com Queijo Coalho", 15.00, 0.00),
        ("Peixe Frito com Pirão", 35.00, 5.00)
    ]
    cursor.executemany("INSERT INTO cardapio (nome, preco, promocao) VALUES (?, ?, ?)", pratos_iniciais)
    conn.commit()

# ========================= INICIAR PROGRAMA =========================
abrir_login()
conn.close()