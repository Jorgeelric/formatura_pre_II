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
# CONFIGURAR DROPBOX
# ----------------------------
DROPBOX_TOKEN = "sl.u.AGHcGDMxKNt5f9y425zck8J8lJPAuTozwAvozpG5frS_gsLMXvl3KMKoHC3D6t6xq2q19-bkS5FOynADPsLPU-3SAipWr6mSkozAyOcvjvqDBHnHOztekbMKDqxoILR4lQkXI4kQHEgOPYmtHq8pH6rN1R6-qNslh4ZdKQ6dUhI1Y5qceqHw4S2ny81b7c8JHd45MSLezTPPwcmyD5-6btsXvu_JaWyX4gI3ZRMO8VYpJJA9MteXR--ec6wmjwHgIDud62CLdAqyzoFrfw9_wqZdfZNDojVEkiUSpRnbDiU8AxGTbZEUvNhHG5d92jDbbtm9vluy5oDNoVkPkVClpvCjyOMrMw1JF-8Z1DKOxuVo_-eHGj4XLa0iVSQ1TFXjpyUZc6ofp2QYNwOVpw1tSK6toy10uCrVy4Ur4bEZd7KM-TF8XN0yY2YZqFKGQJQtoPSw2_Ao00qxHuuI6lgDdmtfeyQ-Cs6G9IArWQdRF7yXMfk4CLqzVoVGgmLq1cGfJG-hw05eLlgiOyJsxMejELbLQGPsPn40tXS00qWDRSdXquK1hgowA7GLBrMz9oPEr4jb6i7zq05qYP8hHwenn6ETXGKQbX4RbRa6mzFXA_GzbVDKQ6preENKIPHZT4igeVWq2DOsoZoiIUgFmGhMPVlAC9BnUCTg-up0S9Ep9b1FcrIvEA1Zk2vNVQwjPhb_6OOBVCqKe6pAXKd7Du9EigOkxUUpuGY2XHBqBYDYjo8fyVW2BQRRWP520VG17KeyPhgs8MKe9eqwxuSmi5tbuBkVna9ac_-yPZLRyi1QGheJiy4_UKw5ezlfnNYxwUuTusS2TSH4rNJIp81AtRtdb0i1V85pUsxsduVDtEbYHXYnFTzXyKn3dPAQQ4QzW0YNbXM257EnM6YldFsV5goGwK8yVDuWe0hRPxqVktoNDNlyMKTsWJyDfbqkWdVYXIht6pjMgC8rw2-hNEfkL4qqCv667AudRK3zPLZP7jN7VyoPEfksE0wtPXpFnPQCEuCakRWZ07ifCG6Q864Qx2a2GFckp3lm5xVzpBrhicZWRn4qjE-cqdYfa4lix4CTYEoSpm-Hk71JFoBBsHEyTZlcE56AUPzLycTTp8GJdhXNN-KdEU_hsXLgsdyvkcK4E9sh3kHIGM59pUYJGhowb9vdDYiwF3iNTypnJV0Aze7nFOMsUJrsd2YuE-v5B0DCpGp7emRNiBNddZtB2ma7OAWv4Vfnw-SwnpTQxix5_iMc5xs5NhJHp_T5yGqquyeYhgYsP04vnCwNgcGqU6ZT9xbvLj59PCKfZXkEkTc6ffV25VLC3i8-BT_3paq-O3fyYxA2dequEA78jIH5bTZGkHnVRfHUG5S0fHjYDaE-jiJTrDo9X5DabU7i-vdOnuguwIp6s_ulbGFjcG1WJrrB46VeIS6rc9O4S1nS5KoCCh_qvnZ8Sg"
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

    dbx.files_create_folder_v2(pasta)

    # Enviar fotos
    for i, photo in enumerate(photos):
        caminho_dropbox = f"{pasta}/foto_{i+1}.jpg"
        conteudo = photo.read()

        dbx.files_upload(
            conteudo,
            caminho_dropbox,
            mute=True
        )

        # Registrar foto no banco
        foto = Foto(aluno_id=aluno.id, caminho=caminho_dropbox)
        db.session.add(foto)
    
    db.session.commit()

    return jsonify({"mensagem": "Fotos enviadas para o Dropbox!"})

# ----------------------------
# INICIAR APP
# ----------------------------
with app.app_context():
    db.create_all()

app.run(debug=True)
