from flask import render_template, redirect, url_for, flash, request, session
from . import administrateur_bp
from app.models import *
from datetime import datetime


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

@administrateur_bp.route('/administrateur/festivals/')
def administrateur_festivals():
    festivals = db.session.execute(db.select(Festival)).scalars().all()
    return render_template("adminFestivals.html", title="Administration des Festivals", festivals=festivals)

@administrateur_bp.route('/administrateur/hebergements/')
def administrateur_hebergements():
    hebergements = db.session.execute(db.select(Hebergement)).scalars().all()
    return render_template("adminHebergements.html", title="Administration des Hébergements", hebergements=hebergements)

@administrateur_bp.route('/administrateur/Groupes/')
def administrateur_groupes():
    groupes = db.session.execute(db.select(Groupe)).scalars().all()
    return render_template("adminGroupes.html", title="Administration des Groupes", groupes=groupes)

@administrateur_bp.route('/administrateur/attribOrganisateur/')
def administrateur_attribOrganisateur():
    festivals = db.session.execute(db.select(Festival)).scalars().all()
    organisateurs = db.session.execute(db.select(Utilisateur).filter(Utilisateur.id_role == 2)).scalars().all()
    return render_template("adminAttribOrganisateur.html", title="Attribution des Organisateurs", festivals=festivals, organisateurs=organisateurs)

from datetime import datetime

@administrateur_bp.route('/administrateur/festivals/ajouter/', methods=['GET', 'POST'])
def ajouter_festival():
    if request.method == 'GET':
        session.pop('_flashes', None)
        nom_pre_rempli = request.args.get('nom', '').strip()
        return render_template("adminAjoutFestival.html", nom_festival=nom_pre_rempli)

    nom_festival = request.form.get('nomfest', '').strip()
    date_debut = request.form.get('date_debut_festival', '').strip()
    date_fin = request.form.get('date_fin_festival', '').strip()
    nb_billets_str = request.form.get('nb_billet_festival', '').strip()
    prix_billet_str = request.form.get('prix_billet_festival', '').strip()

    if not nom_festival or not date_debut or not date_fin or not nb_billets_str or not prix_billet_str:
        flash("Tous les champs sont obligatoires.", "danger")
        return render_template("adminAjoutFestival.html", nom_festival=nom_festival)

    try:
        try:
            date_debut_obj = datetime.strptime(date_debut, '%Y-%m-%d').date()
        except ValueError:
            flash("La date de début a été saisie dans un mauvais format. Veuillez utiliser le format YYYY-MM-DD.", "danger")
            return render_template("adminAjoutFestival.html", nom_festival=nom_festival, date_fin_festival=date_fin, nb_billet_festival=nb_billets_str, prix_billet_festival=prix_billet_str)

        try:
            date_fin_obj = datetime.strptime(date_fin, '%Y-%m-%d').date()
        except ValueError:
            flash("La date de fin a été saisie dans un mauvais format. Veuillez utiliser le format YYYY-MM-DD.", "danger")
            return render_template("adminAjoutFestival.html", nom_festival=nom_festival, date_debut_festival=date_debut, nb_billet_festival=nb_billets_str, prix_billet_festival=prix_billet_str)

        if date_fin_obj < date_debut_obj:
            flash("La date de fin ne peut pas être antérieure à la date de début.", "danger")
            return render_template("adminAjoutFestival.html", nom_festival=nom_festival, nb_billet_festival=nb_billets_str, prix_billet_festival=prix_billet_str)

        try:
            nb_billets = int(nb_billets_str)
            if nb_billets < 0:
                raise ValueError()
        except ValueError:
            flash("Le nombre de billets doit être un nombre entier positif valide.", "danger")
            return render_template("adminAjoutFestival.html", nom_festival=nom_festival, date_debut_festival=date_debut, date_fin_festival=date_fin, prix_billet_festival=prix_billet_str)

        try:
            prix_billet = float(prix_billet_str.replace(',', '.'))
            if prix_billet < 0:
                raise ValueError()
        except ValueError:
            flash("Le prix du billet d'entrée doit être un nombre valide (ex: 15.00 ou 15,00).", "danger")
            return render_template("adminAjoutFestival.html", nom_festival=nom_festival, date_debut_festival=date_debut, date_fin_festival=date_fin, nb_billet_festival=nb_billets_str)

        nouveau_festival = Festival(id_festival=None, nom_festival=nom_festival, date_debut_festival=date_debut_obj, date_fin_festival=date_fin_obj, nb_billet_max=nb_billets, prixBillet=prix_billet)
        db.session.add(nouveau_festival)
        db.session.commit()
        
        flash("Le festival a bien été ajouté.", "success")
        return redirect(url_for('administrateur.administrateur_festivals'))
        
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur lors de l'enregistrement en base de données : {e}", "danger")
        return render_template("adminAjoutFestival.html", nom_festival=nom_festival)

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

@administrateur_bp.route('/administrateur/festivals/modifier/<int:id>', methods=['GET', 'POST'])
def modifier_festival(id):
    if request.method == 'GET':
        session.pop('_flashes', None)

    festival = db.session.get(Festival, id)
    if not festival:
        flash("Festival introuvable.", "warning")
        return redirect(url_for('administrateur.administrateur_festivals'))

    if request.method == 'POST':
        nom_festival = request.form.get('nom_festival', '').strip()
        date_debut = request.form.get('date_debut', '').strip()
        date_fin = request.form.get('date_fin', '').strip()
        nb_billets_str = request.form.get('nb_billet_max', '').strip()
        prixBillet_str = request.form.get('prixBillet', '').strip()

        if not nom_festival or not date_debut or not date_fin or not nb_billets_str or not prixBillet_str:
            flash("Tous les champs sont obligatoires.", "danger")
            return render_template("adminModifFestival.html", festival=festival)

        try:
            date_debut_obj = datetime.strptime(date_debut, '%Y-%m-%d').date()
            date_fin_obj = datetime.strptime(date_fin, '%Y-%m-%d').date()
        except ValueError:
            flash("Le format des dates est incorrect. Veuillez utiliser le format YYYY-MM-DD.", "danger")
            return render_template("adminModifFestival.html", festival=festival)

        if date_fin_obj < date_debut_obj:
            flash("La date de fin ne peut pas être antérieure à la date de début.", "danger")
            return render_template("adminModifFestival.html", festival=festival)

        try:
            nb_billets = int(nb_billets_str)
            if nb_billets < 0:
                raise ValueError()
        except ValueError:
            flash("Le nombre de billets doit être un nombre entier positif valide.", "danger")
            return render_template("adminModifFestival.html", festival=festival)

        try:
            prix_billet = float(prixBillet_str.replace(',', '.'))
            if prix_billet < 0:
                raise ValueError()
        except ValueError:
            flash("Le prix du billet doit être un nombre valide.", "danger")
            return render_template("adminModifFestival.html", festival=festival)

        festival.nom_festival = nom_festival
        festival.date_debut_festival = date_debut_obj
        festival.date_fin_festival = date_fin_obj
        festival.nb_billet_max = nb_billets
        festival.prixBillet = prix_billet

        try:
            db.session.commit()
            flash("Le festival a bien été modifié.", "success")
            return redirect(url_for('administrateur.administrateur_festivals'))
        except Exception as e:
            db.session.rollback()
            flash(f"Impossible de modifier ce festival : {e}", "danger")
            return render_template("adminModifFestival.html", festival=festival)

    return render_template("adminModifFestival.html", festival=festival)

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

@administrateur_bp.route('/administrateur/festivals/supprimer/<int:id>', methods=['POST'])
def supprimer_festival(id):
    festival = db.session.get(Festival, id)

    if festival:
        try:
            db.session.delete(festival)
            db.session.commit()
            flash("Le festival a bien été supprimé.", "success")
        except Exception:
            db.session.rollback()
            flash("Erreur lors de la suppression (contraintes de clés étrangères).", "danger")
    else:
        flash("Festival introuvable.", "warning")

    return redirect(url_for('administrateur.administrateur_festivals'))