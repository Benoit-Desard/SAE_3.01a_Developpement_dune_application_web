from flask import render_template
from . import administrateur_bp

@administrateur_bp.route('/administrateur/')
@administrateur_bp.route('/administrateur/accueil/')
def administrateur_accueil():
    return render_template("administrateur.html", title="Administration des Administrateurs")

@administrateur_bp.route('/administrateur/organisateurs/')
def administrateur_organisateurs():
    return render_template("adminOrganisateurs.html", title="Administration des Organisateurs")

@administrateur_bp.route('/administrateur/utilisateurs/')
def administrateur_utilisateurs():
    return render_template("adminUtilisateurs.html", title="Administration des Utilisateurs")