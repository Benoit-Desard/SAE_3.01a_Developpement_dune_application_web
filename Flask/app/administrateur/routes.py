from flask import render_template, redirect, url_for, flash, request, session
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


@administrateur_bp.route('/administrateur/utilisateurs/ajouter/', methods=['GET', 'POST'])
def ajouter_utilisateur():
    if request.method == 'GET':
        session.pop('_flashes', None)
        email_pre_rempli = request.args.get('email', '').strip()
        return render_template("adminAjoutUser.html", email_saisi=email_pre_rempli)

    email_user = request.form.get('email_user', '').strip()
    mdp_user = request.form.get('mdp_user', '').strip()

    if not email_user or not mdp_user:
        flash("L'adresse e-mail et le mot de passe sont obligatoires.", "danger")
        return render_template("adminAjoutUser.html", email_saisi=email_user)

    existant = db.session.execute(
        db.select(Utilisateur).filter(Utilisateur.email_user == email_user)
    ).scalar_one_or_none()

    if existant:
        flash("Cette adresse e-mail est déjà utilisée par un compte existant.", "danger")
        return render_template("adminAjoutUser.html", email_saisi=email_user)

    try:
        nouvel_utilisateur = Utilisateur(email_user=email_user, mdp_user=mdp_user, id_role=4)
        db.session.add(nouvel_utilisateur)
        db.session.commit()
        flash("L'utilisateur a bien été ajouté.", "success")
        return redirect(url_for('administrateur.administrateur_utilisateurs'))
    except Exception:
        db.session.rollback()
        flash("Erreur lors de l'ajout de l'utilisateur en base de données.", "danger")
        return render_template("adminAjoutUser.html", email_saisi=email_user)


@administrateur_bp.route('/administrateur/organisateurs/ajouter/', methods=['GET', 'POST'])
def ajouter_organisateur():
    if request.method == 'GET':
        session.pop('_flashes', None)
        email_pre_rempli = request.args.get('email', '').strip()
        return render_template("adminAjoutOrga.html", email_saisi=email_pre_rempli)

    email_user = request.form.get('email_user', '').strip()
    mdp_user = request.form.get('mdp_user', '').strip()

    if not email_user or not mdp_user:
        flash("L'adresse e-mail et le mot de passe sont obligatoires.", "danger")
        return render_template("adminAjoutOrga.html", email_saisi=email_user)

    existant = db.session.execute(
        db.select(Utilisateur).filter(Utilisateur.email_user == email_user)
    ).scalar_one_or_none()

    if existant:
        flash("Cette adresse e-mail est déjà utilisée par un compte existant.", "danger")
        return render_template("adminAjoutOrga.html", email_saisi=email_user)

    try:
        nouvel_organisateur = Utilisateur(email_user=email_user, mdp_user=mdp_user, id_role=2)
        db.session.add(nouvel_organisateur)
        db.session.commit()
        flash("L'organisateur a bien été ajouté.", "success")
        return redirect(url_for('administrateur.administrateur_organisateurs'))
    except Exception:
        db.session.rollback()
        flash("Erreur lors de l'ajout de l'organisateur en base de données.", "danger")
        return render_template("adminAjoutOrga.html", email_saisi=email_user)


@administrateur_bp.route('/administrateur/utilisateurs/modifier/<string:email>', methods=['GET', 'POST'])
def modifier_utilisateur(email):
    if request.method == 'GET':
        session.pop('_flashes', None)

    utilisateur = db.session.get(Utilisateur, email)
    if not utilisateur:
        flash("Utilisateur introuvable.", "warning")
        return redirect(url_for('administrateur.administrateur_utilisateurs'))

    if request.method == 'POST':
        nouvel_email = request.form.get('email_user', '').strip()
        nouveau_mdp = request.form.get('mdp_user', '').strip()

        if not nouvel_email:
            flash("L'adresse e-mail est obligatoire.", "danger")
            return render_template("adminModifUser.html", utilisateur=utilisateur)

        if nouvel_email != utilisateur.email_user:
            existant = db.session.execute(
                db.select(Utilisateur).filter(Utilisateur.email_user == nouvel_email)
            ).scalar_one_or_none()

            if existant:
                flash("Cette adresse e-mail est déjà utilisée par un autre compte.", "danger")
                return render_template(
                    "adminModifUser.html",
                    utilisateur=utilisateur,
                    email_saisi=nouvel_email
                )

            utilisateur.email_user = nouvel_email

        if nouveau_mdp:
            utilisateur.mdp_user = nouveau_mdp

        try:
            db.session.commit()
            flash("L'utilisateur a bien été modifié.", "success")
            return redirect(url_for('administrateur.administrateur_utilisateurs'))
        except Exception:
            db.session.rollback()
            flash("Impossible de modifier cet utilisateur (erreur ou contrainte en base de données).", "danger")
            return render_template(
                "adminModifUser.html",
                utilisateur=utilisateur,
                email_saisi=nouvel_email
            )

    return render_template("adminModifUser.html", utilisateur=utilisateur)


@administrateur_bp.route('/administrateur/organisateurs/modifier/<string:email>', methods=['GET', 'POST'])
def modifier_organisateur(email):
    if request.method == 'GET':
        session.pop('_flashes', None)

    organisateur = db.session.get(Utilisateur, email)
    if not organisateur:
        flash("Organisateur introuvable.", "warning")
        return redirect(url_for('administrateur.administrateur_organisateurs'))

    if request.method == 'POST':
        nouvel_email = request.form.get('email_user', '').strip()
        nouveau_mdp = request.form.get('mdp_user', '').strip()

        if not nouvel_email:
            flash("L'adresse e-mail est obligatoire.", "danger")
            return render_template("adminModifOrga.html", organisateur=organisateur)

        if nouvel_email != organisateur.email_user:
            existant = db.session.execute(
                db.select(Utilisateur).filter(Utilisateur.email_user == nouvel_email)
            ).scalar_one_or_none()

            if existant:
                flash("Cette adresse e-mail est déjà utilisée par un autre compte.", "danger")
                return render_template(
                    "adminModifOrga.html",
                    organisateur=organisateur,
                    email_saisi=nouvel_email
                )

            organisateur.email_user = nouvel_email

        if nouveau_mdp:
            organisateur.mdp_user = nouveau_mdp

        try:
            db.session.commit()
            flash("L'organisateur a bien été modifié.", "success")
            return redirect(url_for('administrateur.administrateur_organisateurs'))
        except Exception:
            db.session.rollback()
            flash("Impossible de modifier cet organisateur (erreur ou contrainte en base de données).", "danger")
            return render_template(
                "adminModifOrga.html",
                organisateur=organisateur,
                email_saisi=nouvel_email
            )

    return render_template("adminModifOrga.html", organisateur=organisateur)


@administrateur_bp.route('/administrateur/utilisateurs/supprimer/<string:email>', methods=['POST'])
def supprimer_utilisateur(email):
    utilisateur = db.session.get(Utilisateur, email)

    if utilisateur:
        try:
            db.session.delete(utilisateur)
            db.session.commit()
            flash("L'utilisateur a bien été supprimé.", "success")
        except Exception:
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
        except Exception:
            db.session.rollback()
            flash("Erreur lors de la suppression (contraintes de clés étrangères).", "danger")
    else:
        flash("Organisateur introuvable.", "warning")
    return redirect(url_for('administrateur.administrateur_organisateurs'))