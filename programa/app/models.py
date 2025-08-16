from . import db
from datetime import datetime

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    activo = db.Column(db.Boolean, default=False)
    tokens = db.Column(db.Integer, default=0)
    historial = db.relationship('Historial', backref='usuario', lazy=True)

class Historial(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    info = db.Column(db.Text, nullable=False)

def activar_usuario(user_id):
    user = Usuario.query.get(user_id)
    if user:
        user.activo = True
        db.session.commit()

def desactivar_usuario(user_id):
    user = Usuario.query.get(user_id)
    if user:
        user.activo = False
        db.session.commit()

def agregar_tokens(user_id, cantidad):
    user = Usuario.query.get(user_id)
    if user:
        user.tokens += cantidad
        db.session.commit()

def quitar_tokens(user_id, cantidad):
    user = Usuario.query.get(user_id)
    if user:
        user.tokens = max(user.tokens - cantidad, 0)
        db.session.commit()

def registrar_historial(user_id, info):
    user = Usuario.query.get(user_id)
    if user:
        registro = Historial(user_id=user.id, info=info)
        db.session.add(registro)
        db.session.commit()

def ver_historial(user_id):
    user = Usuario.query.get(user_id)
    if user:
        return Historial.query.filter_by(user_id=user.id).order_by(Historial.fecha.desc()).all()
    return []

