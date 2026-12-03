from hashlib import sha256
from flask import abort, current_app, render_template, redirect, url_for, flash, request, session
from flask_login import current_user, login_required
from sqlalchemy import delete
from . import administrateur_bp
from app.models import *
from app.recommandation import invalider_tous_caches_recommandations
from datetime import datetime


@administrateur_bp.before_request
@login_required
def verifier_acces_administrateur():
    if current_user.id_role != 1:
        abort(403)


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

@administrateur_bp.route('/administrateur/lieux/')
def administrateur_lieux():
    lieux = db.session.execute(db.select(Lieu)).scalars().all()
    return render_template("adminLieux.html", title="Administration des Lieux", lieux=lieux)

@administrateur_bp.route('/administrateur/attribOrganisateur/')
def administrateur_attribOrganisateur():
    festivals = db.session.execute(db.select(Festival)).scalars().all()
    organisateurs = db.session.execute(
        db.select(Utilisateur).filter(Utilisateur.id_role == 2)
    ).scalars().all()
    
    attributions = db.session.execute(db.select(Organiser)).scalars().all()
    liens_existants = [f"{str(a.id_festival)}_{str(a.email_user).strip()}" for a in attributions]
    festival_selectionne_id = request.args.get('festival_id', type=int)
    if not festival_selectionne_id and festivals:
        festival_selectionne_id = festivals[0].id_festival

    return render_template(
        "adminAttribOrganisateur.html",
        title="Attribution des Organisateurs",
        festivals=festivals,
        organisateurs=organisateurs,
        liens_existants=liens_existants,
        festival_selectionne_id=festival_selectionne_id
    )


@administrateur_bp.route('/administrateur/attribOrganisateur/ajouter/', methods=['POST'])
def attribuer_organisateur_festival():
    id_festival = request.form.get('id_festival', type=int)
    email_user = request.form.get('email_user', '').strip()

    if not id_festival or not email_user:
        flash("Informations manquantes pour l'attribution.", "danger")
        return redirect(url_for('administrateur.administrateur_attribOrganisateur'))

    existant = db.session.execute(
        db.select(Organiser).filter_by(id_festival=id_festival, email_user=email_user)
    ).scalar_one_or_none()

    if existant:
        flash("Cet organisateur est déjà attribué à ce festival.", "warning")
    else:
        try:
            nouvelle_attrib = Organiser(id_festival=id_festival, email_user=email_user)
            db.session.add(nouvelle_attrib)
            db.session.commit()
            flash(f"L'organisateur {email_user} a bien été attribué au festival.", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Erreur lors de l'attribution : {e}", "danger")

    return redirect(url_for('administrateur.administrateur_attribOrganisateur', festival_id=id_festival))


@administrateur_bp.route('/administrateur/attribOrganisateur/retirer/', methods=['POST'])
def retirer_organisateur_festival():
    id_festival = request.form.get('id_festival', type=int)
    email_user = request.form.get('email_user', '').strip()

    attrib = db.session.execute(
        db.select(Organiser).filter_by(id_festival=id_festival, email_user=email_user)
    ).scalar_one_or_none()

    if not attrib:
        flash("Cette attribution n'existe pas.", "warning")
    else:
        try:
            db.session.delete(attrib)
            db.session.commit()
            flash(f"L'organisateur {email_user} a été retiré du festival.", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Erreur lors du retrait : {e}", "danger")

    return redirect(url_for('administrateur.administrateur_attribOrganisateur', festival_id=id_festival))

from datetime import datetime

@administrateur_bp.route('/administrateur/hebergements/ajouter/', methods=['GET', 'POST'])
def ajouter_hebergement():
    if request.method == 'GET':
        session.pop('_flashes', None)
        return render_template("adminAjoutHebergement.html")

    nom_hebergement = request.form.get('nom_hebergement', '').strip()
    adresse = request.form.get('adresse_hebergement', '').strip()
    capacite_str = request.form.get('capacite_max', '').strip()

    if not nom_hebergement or not adresse or not capacite_str:
        flash("Tous les champs sont obligatoires.", "danger")
        return render_template("adminAjoutHebergement.html", nom_saisi=nom_hebergement, adresse_saisie=adresse, capacite_saisie=capacite_str)

    try:
        capacite = int(capacite_str)
        if capacite < 1:
            raise ValueError()
    except ValueError:
        flash("La capacité maximale doit être un nombre entier positif.", "danger")
        return render_template("adminAjoutHebergement.html", nom_saisi=nom_hebergement, adresse_saisie=adresse, capacite_saisie=capacite_str)
    try:
        hebergement = Hebergement( id_hebergement=None, nom_hebergement=nom_hebergement, adresse_hebergement=adresse, capacite_max=capacite)
        db.session.add(hebergement)
        db.session.commit()
        flash("L'hébergement a été ajouté avec succès.", "success")
        return redirect(url_for('administrateur.administrateur_hebergements'))
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur lors de l'ajout en base de données : {e}", "danger")
        return render_template("adminAjoutHebergement.html", nom_saisi=nom_hebergement, adresse_saisie=adresse, capacite_saisie=capacite_str)

@administrateur_bp.route('/administrateur/hebergements/supprimer/<int:id_hebergement>/', methods=['POST'])
def supprimer_hebergement(id_hebergement):
    hebergement = db.session.get(Hebergement, id_hebergement)
    if not hebergement:
        flash("L'hébergement n'existe pas.", "warning")
        return redirect(url_for('administrateur.administrateur_hebergements'))

    try:
        db.session.delete(hebergement)
        db.session.commit()
        flash("L'hébergement a été supprimé avec succès.", "success")
    except Exception as e:
        db.session.rollback()
        flash("Erreur lors de la suppression (contraintes de clés étrangères).", "danger")

    return redirect(url_for('administrateur.administrateur_hebergements'))

@administrateur_bp.route('/administrateur/groupes/ajouter/', methods=['GET', 'POST'])
def ajouter_groupe():
    if request.method == 'GET':
        session.pop('_flashes', None)
        return render_template("adminAjoutGroupe.html")

    nom_groupe = request.form.get('nom_groupe', '').strip()
    email_groupe = request.form.get('email_groupe', '').strip()
    description_groupe = request.form.get('description_groupe', '').strip()
    lien_reseaux_grp = request.form.get('lien_reseaux_grp', '').strip()
    lien_videos_grp = request.form.get('lien_videos_grp', '').strip()
    photos_groupe = request.form.get('photos_groupe', '').strip()

    if not nom_groupe:
        flash("Le nom du groupe est obligatoire.", "danger")
        return render_template("adminAjoutGroupe.html", nom_saisi=nom_groupe, email_saisi=email_groupe, description_saisie=description_groupe, reseaux_saisis=lien_reseaux_grp, videos_saisies=lien_videos_grp, photos_saisies=photos_groupe)

    try:
        nouveau_groupe = Groupe( id_groupe=None, nom_groupe=nom_groupe, email_groupe=email_groupe, description_groupe=description_groupe, photos_groupe=photos_groupe, lien_reseaux_grp=lien_reseaux_grp, lien_videos_grp=lien_videos_grp)
        db.session.add(nouveau_groupe)
        db.session.commit()
        flash("Le groupe a été ajouté avec succès.", "success")
        return redirect(url_for('administrateur.administrateur_groupes'))
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur lors de l'ajout en base de données : {e}", "danger")
        return render_template("adminAjoutGroupe.html", nom_saisi=nom_groupe, email_saisi=email_groupe, description_saisie=description_groupe, reseaux_saisis=lien_reseaux_grp, videos_saisies=lien_videos_grp, photos_saisies=photos_groupe)

@administrateur_bp.route('/administrateur/groupes/modifier/<int:id_groupe>/', methods=['GET', 'POST'])
def modifier_groupe(id_groupe):
    if request.method == 'GET':
        session.pop('_flashes', None)

    groupe = db.session.get(Groupe, id_groupe)
    if not groupe:
        flash("Groupe introuvable.", "warning")
        return redirect(url_for('administrateur.administrateur_groupes'))

    if request.method == 'POST':
        nom_groupe = request.form.get('nom_groupe', '').strip()
        email_groupe = request.form.get('email_groupe', '').strip()
        description_groupe = request.form.get('description_groupe', '').strip()
        lien_reseaux_grp = request.form.get('lien_reseaux_grp', '').strip()
        lien_videos_grp = request.form.get('lien_videos_grp', '').strip()
        photos_groupe = request.form.get('photos_groupe', '').strip()

        if not nom_groupe:
            flash("Le nom du groupe est obligatoire.", "danger")
            return render_template("adminModifGroupe.html", groupe=groupe)

        groupe.nom_groupe = nom_groupe
        groupe.email_groupe = email_groupe
        groupe.description_groupe = description_groupe
        groupe.lien_reseaux_grp = lien_reseaux_grp
        groupe.lien_videos_grp = lien_videos_grp
        groupe.photos_groupe = photos_groupe

        try:
            db.session.commit()
            flash("Le groupe a bien été modifié.", "success")
            return redirect(url_for('administrateur.administrateur_groupes'))
        except Exception as e:
            db.session.rollback()
            flash(f"Impossible de modifier ce groupe : {e}", "danger")
            return render_template("adminModifGroupe.html", groupe=groupe)

    return render_template("adminModifGroupe.html", groupe=groupe)


@administrateur_bp.route('/administrateur/groupes/supprimer/<int:id_groupe>/', methods=['POST'])
def supprimer_groupe(id_groupe):
    groupe = db.session.get(Groupe, id_groupe)
    if not groupe:
        flash("Le groupe n'existe pas.", "warning")
        return redirect(url_for('administrateur.administrateur_groupes'))

    try:
        emails_representants = set(db.session.execute(
            db.select(Gerer.email_user).where(Gerer.id_groupe == id_groupe)
        ).scalars().all())

        role_utilisateur = None
        if emails_representants:
            role_utilisateur = db.session.execute(
                db.select(Role).where(Role.nom_role == "Utilisateur")
            ).scalar_one_or_none()
            if not role_utilisateur:
                raise ValueError("Le rôle Utilisateur est introuvable.")

        associations_groupe = (
            Appartenir,
            habiter,
            Affectation_Hebergement,
            Participer,
            Se_produire,
            Enregistrer_favoris,
            AVOIR_TYPE,
            Gerer,
            Preference_Groupe,
        )
        for association in associations_groupe:
            db.session.execute(
                delete(association).where(association.id_groupe == id_groupe)
            )

        if emails_representants:
            emails_avec_autres_groupes = set(db.session.execute(
                db.select(Gerer.email_user).where(
                    Gerer.email_user.in_(emails_representants),
                    Gerer.id_groupe != id_groupe,
                )
            ).scalars().all())
            for email in emails_representants - emails_avec_autres_groupes:
                representant = db.session.get(Utilisateur, email)
                if representant and representant.enroler and representant.enroler.nom_role == "Groupe":
                    representant.id_role = role_utilisateur.id_role

        invalider_tous_caches_recommandations()
        db.session.delete(groupe)
        db.session.commit()
        flash("Le groupe a été supprimé avec succès.", "success")
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Erreur lors de la suppression du groupe %s.", id_groupe)
        flash("Erreur lors de la suppression du groupe et de ses associations.", "danger")

    return redirect(url_for('administrateur.administrateur_groupes'))

@administrateur_bp.route('/administrateur/hebergements/modifier/<int:id_hebergement>/', methods=['GET', 'POST'])
def modifier_hebergement(id_hebergement):
    if request.method == 'GET':
        session.pop('_flashes', None)

    hebergement = db.session.get(Hebergement, id_hebergement)
    if not hebergement:
        flash("Hébergement introuvable.", "warning")
        return redirect(url_for('administrateur.administrateur_hebergements'))

    if request.method == 'POST':
        nom_hebergement = request.form.get('nom_hebergement', '').strip()
        adresse = request.form.get('adresse_hebergement', '').strip()
        capacite_str = request.form.get('capacite_max', '').strip()

        if not nom_hebergement or not adresse or not capacite_str:
            flash("Tous les champs sont obligatoires.", "danger")
            return render_template("adminModifHebergement.html", hebergement=hebergement)

        try:
            capacite = int(capacite_str)
            if capacite < 1:
                raise ValueError()
        except ValueError:
            flash("La capacité maximale doit être un nombre entier positif.", "danger")
            return render_template("adminModifHebergement.html", hebergement=hebergement)

        places_par_jour = {}
        affectations = db.session.execute(
            db.select(Affectation_Hebergement).where(
                Affectation_Hebergement.id_hebergement == id_hebergement
            )
        ).scalars().all()
        for affectation in affectations:
            if affectation.groupe:
                places_par_jour[affectation.date_hebergement] = (
                    places_par_jour.get(affectation.date_hebergement, 0)
                    + max(len(affectation.groupe.appartenances), 1)
                )
        jour_en_surcharge = next(
            (
                (jour, places)
                for jour, places in places_par_jour.items()
                if places > capacite
            ),
            None,
        )
        if jour_en_surcharge:
            jour, places = jour_en_surcharge
            flash(
                f"Cette capacité est inférieure aux {places} place(s) déjà attribuées "
                f"le {jour.strftime('%d/%m/%Y')}.",
                "danger",
            )
            return render_template("adminModifHebergement.html", hebergement=hebergement)

        hebergement.nom_hebergement = nom_hebergement
        hebergement.adresse_hebergement = adresse
        hebergement.capacite_max = capacite

        try:
            db.session.commit()
            flash("L'hébergement a bien été modifié.", "success")
            return redirect(url_for('administrateur.administrateur_hebergements'))
        except Exception as e:
            db.session.rollback()
            flash(f"Impossible de modifier cet hébergement : {e}", "danger")
            return render_template("adminModifHebergement.html", hebergement=hebergement)

    return render_template("adminModifHebergement.html", hebergement=hebergement)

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
        invalider_tous_caches_recommandations()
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
        password_hash = sha256(mdp_user.encode()).hexdigest()
        nouvel_utilisateur = Utilisateur(email_user=email_user, mdp_user=password_hash, id_role=4)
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
        password_hash = sha256(mdp_user.encode()).hexdigest()
        nouvel_organisateur = Utilisateur(email_user=email_user, mdp_user=password_hash, id_role=2)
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
            invalider_tous_caches_recommandations()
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
            utilisateur.mdp_user = sha256(nouveau_mdp.encode()).hexdigest()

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


@administrateur_bp.route('/administrateur/utilisateurs/ajouter-representant/<string:email>', methods=['GET', 'POST'])
def ajouter_representant_groupe(email):
    utilisateur = db.session.get(Utilisateur, email)
    if not utilisateur:
        flash("Utilisateur introuvable.", "warning")
        return redirect(url_for('administrateur.administrateur_utilisateurs'))

    if not utilisateur.enroler or utilisateur.enroler.nom_role != "Utilisateur":
        flash("Seuls les utilisateurs peuvent devenir représentants d'un groupe.", "warning")
        return redirect(url_for('administrateur.administrateur_utilisateurs'))

    if request.method == 'GET':
        session.pop('_flashes', None)
        return render_template("adminAjoutGroupe.html", representant=utilisateur)

    nom_groupe = request.form.get('nom_groupe', '').strip()
    email_groupe = request.form.get('email_groupe', '').strip()
    description_groupe = request.form.get('description_groupe', '').strip()
    lien_reseaux_grp = request.form.get('lien_reseaux_grp', '').strip()
    lien_videos_grp = request.form.get('lien_videos_grp', '').strip()
    photos_groupe = request.form.get('photos_groupe', '').strip()

    if not nom_groupe:
        flash("Le nom du groupe est obligatoire.", "danger")
        return render_template(
            "adminAjoutGroupe.html",
            representant=utilisateur,
            nom_saisi=nom_groupe,
            email_saisi=email_groupe,
            description_saisie=description_groupe,
            reseaux_saisis=lien_reseaux_grp,
            videos_saisies=lien_videos_grp,
            photos_saisies=photos_groupe,
        )

    role_groupe = db.session.execute(
        db.select(Role).filter(Role.nom_role == "Groupe")
    ).scalar_one_or_none()
    if not role_groupe:
        flash("Le rôle Groupe est introuvable.", "danger")
        return redirect(url_for('administrateur.administrateur_utilisateurs'))

    try:
        groupe = Groupe(
            id_groupe=None,
            nom_groupe=nom_groupe,
            email_groupe=email_groupe,
            description_groupe=description_groupe,
            photos_groupe=photos_groupe,
            lien_reseaux_grp=lien_reseaux_grp,
            lien_videos_grp=lien_videos_grp,
        )
        db.session.add(groupe)
        db.session.flush()
        db.session.add(Gerer(id_groupe=groupe.id_groupe, email_user=utilisateur.email_user))
        utilisateur.id_role = role_groupe.id_role
        invalider_tous_caches_recommandations()
        db.session.commit()
        flash("Le groupe a été créé et l'utilisateur en est maintenant le représentant.", "success")
    except Exception:
        db.session.rollback()
        flash("Impossible de créer le groupe et de désigner son représentant.", "danger")

    return redirect(url_for('administrateur.administrateur_utilisateurs'))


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
            organisateur.mdp_user = sha256(nouveau_mdp.encode()).hexdigest()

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
            invalider_tous_caches_recommandations()
            db.session.commit()
            flash("Le festival a bien été supprimé.", "success")
        except Exception:
            db.session.rollback()
            flash("Erreur lors de la suppression (contraintes de clés étrangères).", "danger")
    else:
        flash("Festival introuvable.", "warning")

    return redirect(url_for('administrateur.administrateur_festivals'))


@administrateur_bp.route('/administrateur/lieux/ajouter/', methods=['GET', 'POST'])
def ajouter_lieu():
    if request.method == 'GET':
        session.pop('_flashes', None)
        nom_pre_rempli = request.args.get('nom', '').strip()
        return render_template("adminAjoutLieu.html", nom_lieu=nom_pre_rempli)

    nom_lieu = request.form.get('nom_lieu', '').strip()
    capacite_max_str = request.form.get('jauge_max', '').strip()

    if not nom_lieu or not capacite_max_str:
        flash("Tous les champs sont obligatoires.", "danger")
        return render_template("adminAjoutLieu.html", nom_lieu=nom_lieu, jauge_max=capacite_max_str)

    try:
        jauge_max = int(capacite_max_str)
        if jauge_max < 0:
            raise ValueError()
    except ValueError:
        flash("La jauge maximale doit être un nombre entier positif.", "danger")
        return render_template("adminAjoutLieu.html", nom_lieu=nom_lieu, jauge_max=capacite_max_str)

    try:
        nouveau_lieu = Lieu(id_lieu=None, nom_lieu=nom_lieu, jauge_max=jauge_max)
        db.session.add(nouveau_lieu)
        db.session.commit()
        flash("Le lieu a bien été ajouté.", "success")
        return redirect(url_for('administrateur.administrateur_lieux'))
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur lors de l'enregistrement en base de données : {e}", "danger")
        return render_template("adminAjoutLieu.html", nom_lieu=nom_lieu, jauge_max=capacite_max_str)


@administrateur_bp.route('/administrateur/lieux/modifier/<int:id_lieu>', methods=['GET', 'POST'])
def modifier_lieu(id_lieu):
    if request.method == 'GET':
        session.pop('_flashes', None)

    lieu = db.session.get(Lieu, id_lieu)
    if not lieu:
        flash("Lieu introuvable.", "warning")
        return redirect(url_for('administrateur.administrateur_lieux'))

    if request.method == 'POST':
        nom_lieu = request.form.get('nom_lieu', '').strip()
        capacite_max_str = request.form.get('jauge_max', '').strip()

        if not nom_lieu or not capacite_max_str:
            flash("Tous les champs sont obligatoires.", "danger")
            return render_template("adminModifLieu.html", lieu=lieu)

        try:
            jauge_max = int(capacite_max_str)
            if jauge_max < 0:
                raise ValueError()
        except ValueError:
            flash("La jauge maximale doit être un nombre entier positif.", "danger")
            return render_template("adminModifLieu.html", lieu=lieu)

        lieu.nom_lieu = nom_lieu
        lieu.jauge_max = jauge_max

        try:
            db.session.commit()
            flash("Le lieu a bien été modifié.", "success")
            return redirect(url_for('administrateur.administrateur_lieux'))
        except Exception as e:
            db.session.rollback()
            flash(f"Impossible de modifier ce lieu : {e}", "danger")
            return render_template("adminModifLieu.html", lieu=lieu)

    return render_template("adminModifLieu.html", lieu=lieu)


@administrateur_bp.route('/administrateur/lieux/supprimer/<int:id_lieu>', methods=['POST'])
def supprimer_lieu(id_lieu):
    lieu = db.session.get(Lieu, id_lieu)

    if lieu:
        try:
            db.session.delete(lieu)
            db.session.commit()
            flash("Le lieu a bien été supprimé.", "success")
        except Exception as e:
            db.session.rollback()
            flash("Erreur lors de la suppression (contraintes de clés étrangères ou lié à des événements).", "danger")
    else:
        flash("Lieu introuvable.", "warning")

    return redirect(url_for('administrateur.administrateur_lieux'))