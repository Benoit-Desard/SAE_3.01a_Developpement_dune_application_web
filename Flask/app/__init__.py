import os
from hashlib import sha256

from sqlalchemy import select

from .app import app, db, login_manager
from flask_bootstrap5 import Bootstrap
from app.accueil import accueil_bp
from app.client import client_bp
from app.authentification import auth_bp
from app.organisateur import organisateur_bp
from app.administrateur import administrateur_bp
from app.favoris import favoris_bp
from app.groupe import groupe_bp
from app.billeterie import billeterie_bp
from .models import (
    Base,
    Affectation_Hebergement,
    Cache_Recommandation,
    Preference_Groupe,
    Preference_Style,
    Role,
    Utilisateur,
)


app.register_blueprint(accueil_bp)
app.register_blueprint(client_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(organisateur_bp)
app.register_blueprint(administrateur_bp)
app.register_blueprint(favoris_bp)
app.register_blueprint(groupe_bp)
app.register_blueprint(billeterie_bp)
Bootstrap(app)

login_manager.init_app(app)

with app.app_context():
    Base.metadata.create_all(
        db.engine,
        tables=[
            Preference_Style.__table__,
            Preference_Groupe.__table__,
            Cache_Recommandation.__table__,
            Affectation_Hebergement.__table__,
        ],
    )