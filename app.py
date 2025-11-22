from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import dropbox
import os

# ----------------------------
# CONFIGURAÇÕES DO FLASK
# ----------------------------
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///alunos.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ----------------------------
# CONFIGURAR DROPBOX VIA VARIÁVEL DE AMBIENTE
# ----------------------------
DROPBOX_TOKEN = os.getenv("DROPBOX_ACCESS_TOKEN")

if not DROPBOX_TOKEN:
    raise Exception("ERRO: A variável DROPBOX_ACCESS_TOKEN não está definida!")

dbx = dropbox.Dropbox(DROPBOX_TOKEN)

# ----------------------------
# BANCO DE DADOS
# ----------------------------
class Aluno(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200))
    pasta_dropbox = db.Column(db.String(500))
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)

class Foto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    aluno_id = db.Column(db.Integer, db.ForeignKey('aluno.id'))
    caminho = db.Column(db.String(500))

# ----------------------------
# ROTA DE UPLOAD
# ----------------------------
@app.route("/upload", methods=["POST"])
def upload():
    fullname = request.form.get("fullname")
    photos = request.files.getlist("photos")

    if len(photos) != 5:
        return jsonify({"erro": "Envie exatamente 5 fotos"}), 400

    # Criar registro no banco
    aluno = Aluno(nome=fullname)
    db.session.add(aluno)
    db.session.commit()

    # Criar pasta no Dropbox
    pasta = f"/Alunos/{fullname.replace(' ', '_')}"
    aluno.pasta_dropbox = pasta
    db.session.commit()

    # Criar pasta se não existir
    try:
        dbx.files_create_folder_v2(pasta)
    except dropbox.exceptions.ApiError:
        pass  # caso já exista

    # Enviar fotos
    for i, photo in enumerate(photos):
        caminho_dropbox = f"{pasta}/foto_{i+1}.jpg"
        conteudo = photo.r
