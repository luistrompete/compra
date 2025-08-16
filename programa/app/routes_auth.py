
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from .forms import LoginForm, CreateUserForm
from .models import User
from . import db

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('user.dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if not user or not user.check_password(form.password.data):
            flash('Credenciales inválidas', 'danger')
            return redirect(url_for('auth.login'))
        if not user.is_active:
            flash('Tu cuenta está bloqueada. Contacta al administrador.', 'warning')
            return redirect(url_for('auth.login'))
        login_user(user)
        return redirect(url_for('admin.users' if user.is_admin else 'user.dashboard'))
    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
