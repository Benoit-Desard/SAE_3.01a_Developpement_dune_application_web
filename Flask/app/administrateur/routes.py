from flask import render_template,redirect, url_for, flash
from . import administrateur_bp
from app.models import *

@administrateur_bp.route('/administrateur/')
@administrateur_bp.route('/administrateur/accueil/')
def administrateur_accueil():
    return render_template("administrateur.html", title="Administration des Administrateurs")

@administrateur_bp.route('/administrateur/organisateurs/')
def administrateur_organisateurs():
    organActuel = db.select(Utilisateur).filter(Utilisateur.id_role == 2)
    organisateurs = db.session.execute(organActuel).scalars().all()
    return render_template("adminOrganisateurs.html", title="Administration des Organisateurs", organisateurs=organisateurs)

@administrateur_bp.route('/administrateur/utilisateurs/')
def administrateur_utilisateurs():
    userActuel = db.select(Utilisateur).filter(Utilisateur.id_role == 4)
    utilisateurs = db.session.execute(userActuel).scalars().all()
    return render_template("adminUtilisateurs.html", title="Administration des Utilisateurs", utilisateurs=utilisateurs)

@administrateur_bp.route('/administrateur/utilisateurs/supprimer/<string:email>', methods=['POST'])
def supprimer_utilisateur(email):
    utilisateur = db.session.get(Utilisateur, email)
    
    if utilisateur:
        try:
            db.session.delete(utilisateur)
            db.session.commit()
            flash("L'utilisateur a bien été supprimé.", "success")
        except Exception as e:
            db.session.rollback()
            flash("Erreur lors de la suppression (contraintes de clés étrangères).", "danger")
    else:
        flash("Utilisateur introuvable.", "warning")
        
    return redirect(url_for('administrateur.administrateur_utilisateurs'))

@administrateur_bp.route('/administrateur/organisateurs/supprimer/<string:email>', methods=['POST'])
def supprimer_organisateurs(email):
    organisateur = db.session.get(Utilisateur, email)
    
    if organisateur:
        try:
            db.session.delete(organisateur)
            db.session.commit()
            flash("L'organisateur a bien été supprimé.", "success")
        except Exception as e:
            db.session.rollback()
            flash("Erreur lors de la suppression (contraintes de clés étrangères).", "danger")
    else:
        flash("Organisateur introuvable.", "warning")
    return redirect(url_for('administrateur.administrateur_organisateurs'))