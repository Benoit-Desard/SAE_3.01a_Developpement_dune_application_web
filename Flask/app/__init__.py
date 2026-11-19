import os
from hashlib import sha256

from sqlalchemy import select

from .app import app, db, login_manager
from flask_bootstrap5 import Bootstrap
from app.accueil import accueil_bp
from app.authentification import auth_bp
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

def creation_compteorganisateur():
    with db.session.begin():
        existe_organisateur = db.session.scalar(
            select(Utilisateur).join(Role).where(Role.nom_role == "organisateur")
        )
        if existe_organisateur is not None:
            return

        email = "organisateur"
        mdp = "organisateur"

        organisateur_role = db.session.scalar(
            select(Role).where(Role.nom_role == "organisateur")
        )
        if organisateur_role is None:
            organisateur_role = Role(2, "organisateur")
            db.session.add(organisateur_role)
            db.session.flush()

        db.session.add(
            Utilisateur(
                email_user=email,
                mdp_user=sha256(mdp.encode()).hexdigest(),
                id_role=2,
            )
        )

def creation_comptegroupe():
    with db.session.begin():
        existe_groupe = db.session.scalar(
            select(Utilisateur).join(Role).where(Role.nom_role == "groupe")
        )
        if existe_groupe is not None:
            return

        email = "groupe"
        mdp = "groupe"

        groupe_role = db.session.scalar(
            select(Role).where(Role.nom_role == "groupe")
        )
        if groupe_role is None:
            groupe_role = Role(3, "groupe")
            db.session.add(groupe_role)
            db.session.flush()

        db.session.add(
            Utilisateur(
                email_user=email,
                mdp_user=sha256(mdp.encode()).hexdigest(),
                id_role=3,
            )
        )

def creation_compteclient():
    with db.session.begin():
        existe_client = db.session.scalar(
            select(Utilisateur).join(Role).where(Role.nom_role == "client")
        )
        if existe_client is not None:
            return

        email = "client"
        mdp = "client"

        client_role = db.session.scalar(
            select(Role).where(Role.nom_role == "client")
        )
        if client_role is None:
            client_role = Role(4, "client")
            db.session.add(client_role)
            db.session.flush()

        db.session.add(
            Utilisateur(
                email_user=email,
                mdp_user=sha256(mdp.encode()).hexdigest(),
                id_role=4,
            )
        )

app.register_blueprint(accueil_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(organisateur_bp)
app.register_blueprint(administrateur_bp)

Bootstrap(app)

login_manager.init_app(app)

with app.app_context():
    db.create_all()
    Base.metadata.create_all(db.engine)
    creation_compteadmin()
    creation_compteorganisateur()
    creation_comptegroupe()
    creation_compteclient()
login_manager.init_app(app)
