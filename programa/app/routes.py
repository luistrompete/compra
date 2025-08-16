from flask import Blueprint, render_template, request, redirect, url_for, flash
from . import db
from .models import Usuario

main = Blueprint('main', __name__)

# Ruta principal
@main.route('/')
def index():
    return render_template('index.html')

# Login
@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = Usuario.query.filter_by(username=username, password=password).first()

        if user:
            if user.activo:
                return redirect(url_for('main.dashboard'))
            else:
                flash('Tu cuenta no está activa. Contacta al administrador.', 'danger')
        else:
            flash('Credenciales inválidas', 'danger')

    return render_template('login.html')

# Registro
@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        if Usuario.query.filter_by(username=username).first():
            flash('El usuario ya existe', 'danger')
        elif Usuario.query.filter_by(email=email).first():
            flash('El email ya está registrado', 'danger')
        else:
            nuevo_usuario = Usuario(username=username, email=email, password=password)
            db.session.add(nuevo_usuario)
            db.session.commit()
            flash('Registro exitoso. Espera activación del administrador.', 'success')
            return redirect(url_for('main.login'))

    return render_template('register.html')

# Dashboard
@main.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# =========================
# PANEL DE ADMINISTRACIÓN
# =========================
@main.route("/admin")
def admin_panel():
    usuarios = Usuario.query.all()
    return render_template("admin_panel.html", usuarios=usuarios)

@main.route("/admin/usuario/<int:user_id>", methods=["GET", "POST"])
def admin_usuario(user_id):
    usuario = Usuario.query.get_or_404(user_id)

    if request.method == "POST":
        try:
            nuevo_tokens = int(request.form.get("tokens"))
            usuario.tokens = nuevo_tokens
            db.session.commit()
            flash("Tokens actualizados correctamente", "success")
        except ValueError:
            flash("Cantidad inválida", "danger")

        return redirect(url_for("main.admin_usuario", user_id=user_id))

    compras = Compra.query.filter_by(usuario_id=user_id).all()
    return render_template("admin_usuario.html", usuario=usuario, compras=compras)

