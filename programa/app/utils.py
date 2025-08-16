
import os, random
from flask import current_app
from .models import User
from . import db

def ensure_initial_admin():
    email = os.getenv("INITIAL_ADMIN_EMAIL")
    password = os.getenv("INITIAL_ADMIN_PASSWORD")
    if not email or not password:
        return
    existing = User.query.filter_by(email=email).first()
    if existing:
        return
    admin = User(email=email, is_admin=True, tokens=0, is_active=True)
    admin.set_password(password)
    db.session.add(admin)
    db.session.commit()

def safe_simulator_charge(amount_cents: int):
    # A simple deterministic simulator: approve if amount not divisible by 5, else deny.
    # This is ONLY for demo and never uses PAN.
    if amount_cents % 5 == 0:
        return False, "Simulado: denegado (regla demo)"
    return True, "Simulado: aprobado"

def stripe_test_charge(amount_cents: int, pm: str):
    # Uses Stripe test mode ONLY, never with real PAN; requires STRIPE_API_KEY env var.
    import stripe
    stripe.api_key = current_app.config.get("STRIPE_API_KEY","")
    if not stripe.api_key or "sk_test" not in stripe.api_key:
        raise RuntimeError("Configura STRIPE_API_KEY con una clave de PRUEBA (sk_test_...)")
    # Create a PaymentIntent with a test payment_method like 'pm_card_visa'
    intent = stripe.PaymentIntent.create(
        amount=amount_cents,
        currency="usd",
        payment_method=pm,
        confirm=True
    )
    status = intent.status  # 'succeeded', 'requires_action', 'requires_payment_method', etc.
    if status == "succeeded":
        return True, "Stripe Test: aprobado"
    else:
        return False, f"Stripe Test: estado {status}"
