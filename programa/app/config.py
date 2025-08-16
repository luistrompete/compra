import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave_secreta_cualquiera'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Ruta absoluta a la base de datos dentro de instance/
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, '../instance/database.db')

