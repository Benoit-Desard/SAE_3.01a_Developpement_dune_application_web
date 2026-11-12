from .app import app, db, login_manager
from flask_bootstrap5 import Bootstrap
from app.accueil import accueil_bp
from app.authentification import auth_bp
from app.menu import menu_bp
from app.organisateur import organisateur_bp

app.register_blueprint(accueil_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(menu_bp)
app.register_blueprint(organisateur_bp)

Bootstrap(app)

login_manager.init_app(app)

with app.app_context():
    db.create_all()