from flask import render_template
from . import organisateur_bp

@organisateur_bp.route('/organisateur/')
@organisateur_bp.route('/organisateur/accueil/')
def accueil():
    return render_template("accueilOrganisateur.html", title="Accueil - Organisateurs")

@organisateur_bp.route('/organisateur/billets/')
def billets():
    return render_template("billets.html", title="Administration des billets")

@organisateur_bp.route('/organisateur/hebergements/')
def hebergements():
    return render_template("hebergements.html", title="Administration des hébergements")

@organisateur_bp.route('/organisateur/planning/')
def planning():
    return render_template("planning.html", title="Administration du planning")

@organisateur_bp.route('/organisateur/evenements/')
def evenements():
    return render_template("evenements.html", title="Administration des événements")

@organisateur_bp.route('/organisateur/groupes/')
def groupes():
    return render_template("groupes.html", title="Administration des groupes")

@organisateur_bp.route('/organisateur/compte/')
def compte():
    return render_template("compteOrganisateur.html", title="Administration du compte")
