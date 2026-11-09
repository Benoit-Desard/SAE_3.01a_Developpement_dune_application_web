from .app import app, login_manager
from app.accueil import accueil_bp
from app.connexion import connexion_bp

app.register_blueprint(accueil_bp)
app.register_blueprint(connexion_bp)

login_manager.init_app(app)