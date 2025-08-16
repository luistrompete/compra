
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from .forms import TestPaymentForm
from .models import Attempt, User
from .utils import safe_simulator_charge, stripe_test_charge
from . import db

user_bp = Blueprint('user', __name__)

@user_bp.route('/')
def home():
    return redirect(url_for('auth.login'))

@user_bp.route('/dashboard', methods=['GET','POST'])
@login_required
def dashboard():
    form = TestPaymentForm()
    # set default mode from config
    form.mode.data = current_app.config.get('PAYMENT_MODE','simulator')
    if form.validate_on_submit():
        if current_user.tokens <= 0:
            flash('Sin tokens. Contacta al administrador para recargar.', 'warning')
            return redirect(url_for('user.dashboard'))
        mode = form.mode.data
        amount = form.amount.data
        try:
            if mode == 'simulator':
                ok, msg = safe_simulator_charge(amount)
            elif mode == 'stripe_test':
                ok, msg = stripe_test_charge(amount, form.test_method.data)
            else:
                ok, msg = False, 'Modo no válido'
        except Exception as e:
            ok, msg = False, f'Error: {e}'

        # consume token
        u = User.query.get(current_user.id)
        u.tokens = max(0, (u.tokens or 0) - 1)
        db.session.add(u)

        attempt = Attempt(
            user_id=current_user.id,
            status='approved' if ok else 'denied',
            amount_cents=amount,
            brand=form.brand.data.strip() if form.brand.data else None,
            last4=form.last4.data.strip() if form.last4.data else None
        )
        db.session.add(attempt)
        db.session.commit()

        if ok:
            flash('✅ Aprobada: ' + msg, 'success')
        else:
            flash('❌ Denegada: ' + msg, 'danger')
        return redirect(url_for('user.dashboard'))
    logs = Attempt.query.filter_by(user_id=current_user.id).order_by(Attempt.created_at.desc()).limit(50).all()
    return render_template('user/dashboard.html', form=form, logs=logs, tokens=current_user.tokens)
