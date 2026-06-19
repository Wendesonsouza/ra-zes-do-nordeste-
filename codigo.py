from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

# Configuração do app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///raizes.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ------------------------
# MODELOS DO BANCO
# ------------------------
class Cliente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    senha = db.Column(db.String(100))
    pontos = db.Column(db.Integer, default=0)

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    senha = db.Column(db.String(100))

class Prato(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    descricao = db.Column(db.String(200))
    preco = db.Column(db.Float)
    estoque = db.Column(db.Integer)

class Pedido(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('cliente.id'))
    prato_id = db.Column(db.Integer, db.ForeignKey('prato.id'))
    status = db.Column(db.String(50))
    forma_pagamento = db.Column(db.String(50))

# ------------------------
# ROTAS CLIENTE
# ------------------------
@app.route("/cliente/register", methods=["POST"])
def register_cliente():
    data = request.json
    novo = Cliente(nome=data["nome"], email=data["email"], senha=data["senha"])
    db.session.add(novo)
    db.session.commit()
    return jsonify({"msg": "Cliente registrado!"})

@app.route("/cliente/pratos", methods=["GET"])
def listar_pratos():
    pratos = Prato.query.all()
    return jsonify([{"id": p.id, "nome": p.nome, "preco": p.preco, "estoque": p.estoque} for p in pratos])

@app.route("/cliente/pedido", methods=["POST"])
def fazer_pedido():
    data = request.json
    pedido = Pedido(cliente_id=data["cliente_id"], prato_id=data["prato_id"],
                    status="pendente", forma_pagamento=data["forma_pagamento"])
    db.session.add(pedido)
    db.session.commit()
    return jsonify({"msg": "Pedido realizado!"})

# ------------------------
# ROTAS ADMIN
# ------------------------
@app.route("/admin/pedidos", methods=["GET"])
def ver_pedidos():
    pedidos = Pedido.query.all()
    return jsonify([{"id": p.id, "status": p.status, "forma_pagamento": p.forma_pagamento} for p in pedidos])

@app.route("/admin/pedido/<int:id>", methods=["PUT"])
def atualizar_status(id):
    data = request.json
    pedido = Pedido.query.get(id)
    pedido.status = data["status"]
    db.session.commit()
    return jsonify({"msg": "Status atualizado!"})

@app.route("/admin/estoque/<int:id>", methods=["PUT"])
def atualizar_estoque(id):
    data = request.json
    prato = Prato.query.get(id)
    prato.estoque = data["estoque"]
    db.session.commit()
    return jsonify({"msg": "Estoque atualizado!"})

# ------------------------
# INICIALIZAÇÃO
# ------------------------
if __name__ == "__main__":
    db.create_all()  # cria tabelas automaticamente
    app.run(debug=True)
