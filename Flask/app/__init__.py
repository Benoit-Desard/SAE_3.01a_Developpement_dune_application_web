import os
from hashlib import sha256

from sqlalchemy import select

from .app import app, db, login_manager
from flask_bootstrap5 import Bootstrap
from app.accueil import accueil_bp
from app.authentification import auth_bp
from app.menu import menu_bp
from app.organisateur import organisateur_bp
from app.administrateur import administrateur_bp
from .models import Base, Role, Utilisateur


def creation_compteadmin():
    with db.session.begin():
        existe_admin = db.session.scalar(
            select(Utilisateur).join(Role).where(Role.nom_role == "admin")
        )
        if existe_admin is not None:
            return

        email = "admin@gmail.com"
        mdp = "admin1234"

        admin_role = db.session.scalar(
            select(Role).where(Role.nom_role == "admin")
        )
        if admin_role is None:
            admin_role = Role(1, "admin")
            db.session.add(admin_role)
            db.session.flush()

        db.session.add(
            Utilisateur(
                email_user=email,
                mdp_user=sha256(mdp.encode()).hexdigest(),
                id_role=1,
            )
        )


app.register_blueprint(accueil_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(menu_bp)
app.register_blueprint(organisateur_bp)
app.register_blueprint(administrateur_bp)

Bootstrap(app)

login_manager.init_app(app)

with app.app_context():
    db.create_all()
    Base.metadata.create_all(db.engine)
    creation_compteadmin()