
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from .models import User, Attempt
from .forms import CreateUserForm, TokenAdjustForm, ToggleActiveForm
from . import db

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Acceso de administrador requerido.', 'danger')
            return redirect(url_for('auth.login'))
        return func(*args, **kwargs)
    return wrapper

@admin_bp.route('/')
@login_required
@admin_required
def index():
    users_count = User.query.count()
    attempts_count = Attempt.query.count()
    approved = Attempt.query.filter_by(status='approved').count()
    denied = Attempt.query.filter_by(status='denied').count()
    return render_template('admin/index.html', users_count=users_count, attempts_count=attempts_count, approved=approved, denied=denied)

@admin_bp.route('/users', methods=['GET','POST'])
@login_required
@admin_required
def users():
    form = CreateUserForm()
    if form.validate_on_submit():
        email = form.email.data.lower()
        if User.query.filter_by(email=email).first():
            flash('Email ya registrado.', 'warning')
        else:
            u = User(email=email, is_admin=False, is_active=True, tokens=form.tokens.data or 0)
            u.set_password(form.password.data)
            db.session.add(u)
            db.session.commit()
            flash('Usuario creado.', 'success')
        return redirect(url_for('admin.users'))
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', form=form, users=all_users)

@admin_bp.route('/user/<int:user_id>/tokens', methods=['POST'])
@login_required
@admin_required
def adjust_tokens(user_id):
    user = User.query.get_or_404(user_id)
    form = TokenAdjustForm()
    if form.validate_on_submit():
        user.tokens = form.tokens.data
        db.session.commit()
        flash('Tokens actualizados.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/user/<int:user_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_active(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    flash('Estado del usuario actualizado.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/attempts')
@login_required
@admin_required
def attempts():
    logs = Attempt.query.order_by(Attempt.created_at.desc()).limit(200).all()
    return render_template('admin/attempts.html', logs=logs)
