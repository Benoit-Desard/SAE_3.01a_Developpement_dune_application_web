from flask import render_template
from . import organisateur_bp

@organisateur_bp.route('/organisateur/')
@organisateur_bp.route('/organisateur/accueil/')
def organisateur_accueil():
    return render_template("organisateur.html", title="Administration des Organisateurs")

@organisateur_bp.route('/organisateur/billets/')
def organisateur_billets():
    return render_template("billets.html", title="Administration des billets")

@organisateur_bp.route('/organisateur/hebergements/')
def organisateur_hebergements():
    return render_template("hebergements.html", title="Administration des hébergements")

@organisateur_bp.route('/organisateur/planning/')
def organisateur_planning():
    return render_template("planning.html", title="Administration du planning")

@organisateur_bp.route('/organisateur/adminOrganisateur/')
def organisateur_adminOrganisateur():
    return render_template("adminOrganisateur.html", title="Administration des Organisateurs")

@organisateur_bp.route('/organisateur/evenements/')
def organisateur_evenements():
    return render_template("evenements.html", title="Administration des Événements")

@organisateur_bp.route('/organisateur/groupes/')
def organisateur_groupes():
    return render_template("groupes.html", title="Administration des Groupes")