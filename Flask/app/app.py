from flask import Flask
app = Flask(__name__)

app.config.from_object('config')

from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
db.init_app(app)

from flask_bootstrap5 import Bootstrap
Bootstrap(app)

from flask_login import LoginManager
login_manager = LoginManager()
login_manager.login_view = "auth.connexion"