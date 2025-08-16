
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, IntegerField, SelectField
from wtforms.validators import DataRequired, Email, Length, NumberRange

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    submit = SubmitField('Ingresar')

class CreateUserForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    tokens = IntegerField('Tokens', default=0, validators=[NumberRange(min=0)])
    submit = SubmitField('Crear usuario')

class TokenAdjustForm(FlaskForm):
    tokens = IntegerField('Tokens a asignar', validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField('Actualizar tokens')

class ToggleActiveForm(FlaskForm):
    submit = SubmitField('Cambiar estado')

class TestPaymentForm(FlaskForm):
    amount = IntegerField('Monto (en centavos)', validators=[DataRequired(), NumberRange(min=1)])
    mode = SelectField('Modo', choices=[('simulator','Simulador seguro'),('stripe_test','Stripe Test Mode')])
    test_method = SelectField('Stripe Test Method', choices=[
        ('pm_card_visa','Aprobado (Visa)'),
        ('pm_card_chargeDeclined','Denegado (charge declined)'),
        ('pm_card_authenticationRequired','Requiere autenticación (simulado)')
    ])
    brand = StringField('Marca (opcional, p.ej. VISA)')
    last4 = StringField('Últimos 4 (opcional)', validators=[Length(min=0, max=4)])
    submit = SubmitField('Ejecutar prueba')
