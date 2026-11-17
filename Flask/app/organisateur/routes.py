from flask import render_template
from . import organisateur_bp

@organisateur_bp.route('/organisateur/')
def organisateur_accueil():
    return render_template("organisateur.html", title="Organisateur")

@organisateur_bp.route('/organisateur/billets/')
def organisateur_billets():
    return render_template("billets.html", title="Organisateur")

@organisateur_bp.route('/organisateur/hebergements/')
def organisateur_hebergements():
    return render_template("hebergements.html", title="Organisateur")

@organisateur_bp.route('/organisateur/planning/')
def organisateur_planning():
    return render_template("planning.html", title="Organisateur")

@organisateur_bp.route('/organisateur/adminOrganisateur/')
def organisateur_adminOrganisateur():
    return render_template("adminOrganisateur.html", title="Administration des Organisateurs")