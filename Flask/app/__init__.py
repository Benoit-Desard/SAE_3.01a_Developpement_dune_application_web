from .app import app, login_manager
from app.accueil import accueil_bp
from app.connexion import connexion_bp
from app.menu import menu_bp

app.register_blueprint(accueil_bp)
app.register_blueprint(connexion_bp)
app.register_blueprint(menu_bp)

from flask_bootstrap5 import Bootstrap 
Bootstrap(app)

login_manager.init_app(app)