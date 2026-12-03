from datetime import datetime, time, date, timedelta
from decimal import Decimal, InvalidOperation
from flask import render_template, redirect, url_for, flash, request, session, jsonify
from flask_login import current_user, logout_user
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from . import organisateur_bp
from app.models import *
from app.recommandation import invalider_cache_recommandations, invalider_tous_caches_recommandations


def viderPopUpMsg():
    """
    Supprime les messages flash (pop-up d'information) de la session.
    Cette fonction est utilisée pour éviter l'affichage répétitif des messages flash
    lors du passage d'une page à une autre.
    """
    if request.method == 'GET':
        session.pop('_flashes', None)

def parserTemps(val):
    """Convertit le string val en objet Time
    Args:
        val (String): Le temps au format "HH:MM" ou "HH:MM:SS"
    Returns:
        time: L'objet Time correspondant au temps passé en argument, ou `None` si la valeur est vide.
    """
    if not val:
        return None
    parts = val.strip().split(":")
    if len(parts) == 2:
        return time(int(parts[0]), int(parts[1]), 0)
    return time(int(parts[0]), int(parts[1]), int(parts[2]))

def parserDateTps(val):
    """
    Convertit une chaîne de caractères en un objet `datetime`.
    Args:
        val (str): Chaîne de caractères représentant une date + temps (ex: '2025-04-05 14:30:00').
    Returns:
        datetime: Objet `datetime` correspondant à la date passée en argument, ou `None` si la valeur est vide.
    """
    if not val:
        return None
    return datetime.fromisoformat(val.strip())

def festivalLePlusRecent(festival):
    """
    Génère un critère de tri pour déterminer le festival le plus récent.
    Cette fonction est utilisée pour trier les festivals en fonction de leur date de début,
    puis de leur date de fin, et de leur ID.

    Args:
        festival (Festival): Un festival contenant les attributs `date_debut_festival`, `date_fin_festival` et `id_festival`.

    Returns:
        tuple: Un tuple contenant la date de début, la date de fin et l'ID du festival, utilisé pour le tri.
    """
    return (
        festival.date_debut_festival or date.min,
        festival.date_fin_festival or date.min,
        festival.id_festival,
    )

def getFestivalsOrganisateur():
    """
    Récupère la liste des festivals auxquels l'utilisateur actif est organisateur.
    Si l'utilisateur n'est pas authentifié, retourne une liste vide.
    La liste des festivals est triée dans l'ordre décroissant selon la date de début,
    puis la date de fin, et enfin l'ID du festival (via la fonction `festivalLePlusRecent`).

    Returns:
        list[Festival]: Liste des festivals associés à l'utilisateur actif, triée par ordre chronologique inverse.
    """
    if not current_user.is_authenticated:
        return []
    utilisateur_email = current_user.get_id()
    requete = ( db.select(Festival) .join(Organiser, Organiser.id_festival == Festival.id_festival) .filter(Organiser.email_user == utilisateur_email))
    festivals = db.session.execute(requete).scalars().all()
    festivals.sort(key=festivalLePlusRecent, reverse=True)
    return festivals

def getFestivalActuel(festivals):
    """
    Récupère le festival actif en fonction de l'ID stocké dans la session.
    Si aucun festival n'est fourni ou si l'ID de la session n'est pas valide,
    le festival actif est mis à jour et renvoyé.
    Args:
        festivals (list[Festival]): Liste des festivals.

    Returns:
        Festival: Le festival actif, ou `None` si la liste est vide.
    """
    if not festivals:
        session.pop("festival_actif_id", None)
        return None
    idValides = {}
    for f in festivals:
        idValides[f.id_festival] = f
    idSession = session.get("festival_actif_id")
    if idSession in idValides:
        return idValides[idSession]
    festivalRecent = festivals[0]
    session["festival_actif_id"] = festivalRecent.id_festival
    return festivalRecent

def recupFestActif(estJson=False):
    """
    Vérifie si un festival actif est disponible pour l'utilisateur.
    Si aucun festival n'est attribué à l'utilisateur, un message d'erreur est renvoyé.
    Args:
        estJson (bool): Si `True`, renvoie une réponse JSON au lieu d'une redirection.
    Returns:
        tuple: Un tuple contenant `None` si aucun festival n'est attribué, `None` si aucun festival n'est attribué, et une réponse Flask (redirection ou JSON) indiquant l'erreur.
    """
    festivals = getFestivalsOrganisateur()
    festivalActif = getFestivalActuel(festivals)
    if not festivalActif:
        msg = "Aucun festival ne vous est attribué. Vous ne pouvez pas gérer de contenu tant qu'un festival ne vous est pas lié."
        if estJson:
            return None, None, (jsonify({"ok": False, "message": msg}), 403)
        flash(msg, "warning")
        return None, None, redirect(url_for('organisateur.accueil'))
    return festivals, festivalActif, None

def dureeEnMinutes(tps):
    """
    Calcule la durée en minutes à partir d'un objet `time`.
    Args:
        tps (time): Objet `time` représentant une durée ou une heure.
    Returns:
        int: Durée en minutes calculée à partir de l'objet `time`, ou 60 si l'objet est vide.
    """
    if not tps:
        return 60
    return tps.hour * 60 + tps.minute

def dateEtMinutesPlanning(debut):
    datePlanning = debut.date()
    if debut.hour < 4:
        datePlanning -= timedelta(days=1)
    debutJournee = datetime.combine(datePlanning, time(8, 0))
    minutesDepuisDebut = int((debut - debutJournee).total_seconds() // 60)
    return datePlanning, minutesDepuisDebut

def evenementDansPlageHoraire(debut, duree, festival):
    if debut is None:
        return True
    datePlanning, minutesDepuisDebut = dateEtMinutesPlanning(debut)
    if minutesDepuisDebut < 0 or minutesDepuisDebut + dureeEnMinutes(duree) > 20 * 60:
        return False
    if festival.date_debut_festival and datePlanning < festival.date_debut_festival:
        return False
    if festival.date_fin_festival and datePlanning > festival.date_fin_festival:
        return False
    return True

def plageTotaleEvenement(even, debut=None):
    """
    Calcule la plage horaire totale d'un événement, en tenant compte du montage et du démontage.
    Cette fonction détermine la date et l'heure de début et de fin totales de l'événement,
    en ajoutant le temps de montage avant le début de l'événement et le temps de démontage
    après la fin de l'événement.

    Args:
        even (Evenement): Un événement.
        debut (datetime, optional): Heure de début à utiliser à la place de celle enregistrée.

    Returns:
        tuple: Un tuple contenant :
            - `datetime`: Date et heure de début totale (avant montage).
            - `datetime`: Date et heure de fin totale (après démontage).
    """
    if debut is None:
        debut = even.date_debut_evenement
    dureeMin = dureeEnMinutes(even.duree)
    fin = debut + timedelta(minutes=dureeMin)
    maxMontage = 0
    maxDemontage = 0
    for sp in even.se_produire:
        if sp.temps_montage:
            maxMontage = max(maxMontage, dureeEnMinutes(sp.temps_montage))
        if sp.temps_demontage:
            maxDemontage = max(maxDemontage, dureeEnMinutes(sp.temps_demontage))
    return debut - timedelta(minutes=maxMontage), fin + timedelta(minutes=maxDemontage)

@organisateur_bp.route('/organisateur/', methods=['GET', 'POST'])
@organisateur_bp.route('/organisateur/accueil/', methods=['GET', 'POST'])
def accueil():
    viderPopUpMsg()
    festivals = getFestivalsOrganisateur()
    if request.method == 'POST':
        if not festivals:
            flash("Aucun festival ne vous est attribué.", "warning")
            return redirect(url_for('organisateur.accueil'))

        idChoisi = request.form.get('id_festival', type=int)
        idsValides = {f.id_festival for f in festivals}
        if idChoisi in idsValides:
            session["festival_actif_id"] = idChoisi
            flash("Festival sélectionné mis à jour.", "success")
        else:
            flash("Ce festival n'est pas associé à votre compte.", "warning")
        return redirect(url_for('organisateur.accueil'))

    festivalActif = getFestivalActuel(festivals)
    return render_template( "accueilOrganisateur.html", title="Accueil - Organisateurs", festivals=festivals, festival_actif=festivalActif)

@organisateur_bp.route('/organisateur/festival/se-retirer/', methods=['POST'])
def seRetirerFestival():
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    idFestival = request.form.get('id_festival', type=int) or festivalActif.id_festival
    if idFestival != festivalActif.id_festival:
        flash("Sélection de festival invalide.", "warning")
        return redirect(url_for('organisateur.accueil'))
    lien = db.session.get(Organiser, (idFestival, current_user.get_id()))
    if not lien:
        flash("Vous n'êtes pas rattaché à ce festival.", "warning")
        return redirect(url_for('organisateur.accueil'))
    try:
        db.session.delete(lien)
        db.session.commit()
        session.pop("festival_actif_id", None)
        flash("Vous vous êtes retiré de ce festival.", "success")
    except Exception:
        db.session.rollback()
        flash("Impossible de vous retirer de ce festival.", "danger")
    return redirect(url_for('organisateur.accueil'))

@organisateur_bp.route('/organisateur/hebergements/')
def hebergements():
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    listeHebergements = db.session.execute(db.select(Hebergement)).scalars().all()
    return render_template( "hebergements.html", title="Administration des hébergements", festival_actif=festivalActif, hebergements=listeHebergements)

@organisateur_bp.route('/organisateur/hebergements/ajouter/', methods=['GET', 'POST'])
def ajouterHebergement():
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    nomPre = request.args.get('nom', '').strip()
    if request.method == 'POST':
        nom = request.form.get('nom_hebergement', '').strip()
        adresse = request.form.get('adresse_hebergement', '').strip()
        capacite = request.form.get('capacite_max', type=int)
        if not nom or not adresse or capacite is None:
            flash("Tous les champs sont obligatoires.", "danger")
            return render_template( "orgaAjoutHebergement.html", festival_actif=festivalActif, nom_saisi=nom, adresse_saisie=adresse, capacite_saisie=capacite)
        if capacite < 1:
            flash("La capacité doit être au moins égale à une place.", "danger")
            return render_template("orgaAjoutHebergement.html", festival_actif=festivalActif, nom_saisi=nom, adresse_saisie=adresse, capacite_saisie=capacite)
        try:
            nouveau = Hebergement(id_hebergement=None, nom_hebergement=nom, adresse_hebergement=adresse, capacite_max=capacite)
            db.session.add(nouveau)
            db.session.commit()
            flash("L'hébergement a bien été ajouté.", "success")
            return redirect(url_for('organisateur.hebergements'))
        except Exception:
            db.session.rollback()
            flash("Erreur lors de l'ajout de l'hébergement.", "danger")
    return render_template("orgaAjoutHebergement.html", festival_actif=festivalActif, nom_saisi=nomPre)

@organisateur_bp.route('/organisateur/hebergements/modifier/<int:id_hebergement>/', methods=['GET', 'POST'])
def modifierHebergement(id_hebergement):
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    hebergement = db.session.get(Hebergement, id_hebergement)
    if not hebergement:
        flash("Hébergement introuvable.", "warning")
        return redirect(url_for('organisateur.hebergements'))
    if request.method == 'POST':
        nom = request.form.get('nom_hebergement', '').strip()
        adresse = request.form.get('adresse_hebergement', '').strip()
        capacite = request.form.get('capacite_max', type=int)
        if not nom or not adresse or capacite is None:
            flash("Tous les champs sont obligatoires.", "danger")
            return render_template("orgaModifHebergement.html", festival_actif=festivalActif, hebergement=hebergement)
        if capacite < 1:
            flash("La capacité doit être au moins égale à une place.", "danger")
            return render_template("orgaModifHebergement.html", festival_actif=festivalActif, hebergement=hebergement)

        placesParJour = {}
        affectations = db.session.execute(
            db.select(Affectation_Hebergement).where(
                Affectation_Hebergement.id_hebergement == id_hebergement
            )
        ).scalars().all()
        for affectation in affectations:
            if affectation.groupe:
                placesParJour[affectation.date_hebergement] = (
                    placesParJour.get(affectation.date_hebergement, 0)
                    + max(len(affectation.groupe.appartenances), 1)
                )
        jourEnSurcharge = next(
            (
                (jour, places)
                for jour, places in placesParJour.items()
                if places > capacite
            ),
            None,
        )
        if jourEnSurcharge:
            jour, places = jourEnSurcharge
            flash(
                f"Cette capacité est inférieure aux {places} place(s) déjà attribuées "
                f"le {jour.strftime('%d/%m/%Y')}.",
                "danger",
            )
            return render_template(
                "orgaModifHebergement.html",
                festival_actif=festivalActif,
                hebergement=hebergement,
            )
        try:
            hebergement.nom_hebergement = nom
            hebergement.adresse_hebergement = adresse
            hebergement.capacite_max = capacite
            db.session.commit()
            flash("L'hébergement a bien été modifié.", "success")
            return redirect(url_for('organisateur.hebergements'))
        except Exception:
            db.session.rollback()
            flash("Erreur lors de la modification de l'hébergement.", "danger")
    return render_template("orgaModifHebergement.html", festival_actif=festivalActif, hebergement=hebergement)

@organisateur_bp.route('/organisateur/hebergements/supprimer/<int:id_hebergement>/', methods=['POST'])
def supprimerHebergement(id_hebergement):
    _, _, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    hebergement = db.session.get(Hebergement, id_hebergement)
    if hebergement:
        try:
            db.session.delete(hebergement)
            db.session.commit()
            flash("L'hébergement a bien été supprimé.", "success")
        except Exception:
            db.session.rollback()
            flash("Impossible de supprimer cet hébergement (utilisé ailleurs).", "danger")
    else:
        flash("Hébergement introuvable.", "warning")
    return redirect(url_for('organisateur.hebergements'))

@organisateur_bp.route('/organisateur/billets/', methods=['GET', 'POST'])
def billets():
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage

    if request.method == 'POST':
        prixSaisi = request.form.get('prixBillet', '').strip().replace(',', '.')
        try:
            nouveauPrix = Decimal(prixSaisi)
            if not nouveauPrix.is_finite() or nouveauPrix < 0:
                raise InvalidOperation
            festivalActif.prixBillet = nouveauPrix
            db.session.commit()
            flash("Le prix du billet a bien été modifié.", "success")
        except (InvalidOperation, ValueError):
            db.session.rollback()
            flash("Veuillez saisir un prix valide et positif.", "danger")
        except Exception:
            db.session.rollback()
            flash("Erreur lors de la modification du prix du billet.", "danger")
        return redirect(url_for('organisateur.billets'))

    listeBillets = db.session.execute(
        db.select(Billet).filter(Billet.id_festival == festivalActif.id_festival)
    ).scalars().all()
    return render_template("billets.html", title="Administration des billets", festival_actif=festivalActif, billets=listeBillets)

@organisateur_bp.route('/organisateur/billets/supprimer/<int:id_billet>/', methods=['POST'])
def supprimerBillet(id_billet):
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    billet = db.session.get(Billet, id_billet)
    if billet and billet.id_festival == festivalActif.id_festival:
        try:
            invalider_cache_recommandations(billet.email_user)
            db.session.delete(billet)
            db.session.commit()
            flash("Le billet a bien été supprimé.", "success")
        except Exception:
            db.session.rollback()
            flash("Impossible de supprimer ce billet.", "danger")
    else:
        flash("Billet introuvable pour ce festival.", "warning")
    return redirect(url_for('organisateur.billets'))

@organisateur_bp.route('/organisateur/evenements/')
def evenements():
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    req = ( db.select(Evenement) .join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement) .filter(Se_derouler.id_festival == festivalActif.id_festival))
    listeEvenements = db.session.execute(req).scalars().all()
    return render_template( "evenements.html", title="Administration des événements", festival_actif=festivalActif, evenements=listeEvenements)

@organisateur_bp.route('/organisateur/evenements/ajouter/', methods=['GET', 'POST'])
def ajouterEvenement():
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    nomPre = request.args.get('nom', '').strip()
    lieux = db.session.execute(db.select(Lieu)).scalars().all()
    if request.method == 'POST':
        nom = request.form.get('nom_evenement', '').strip()
        dateDebut = parserDateTps(request.form.get('date_debut_evenement'))
        duree = parserTemps(request.form.get('duree'))
        idLieu = request.form.get('id_lieu', type=int)
        estGratuit = bool(request.form.get('est_gratuit'))
        necessitePreinscription = bool(request.form.get('necessite_preinscription'))
        estPublic = bool(request.form.get('est_public'))
        if not nom:
            flash("Le nom de l'événement est obligatoire.", "danger")
            return render_template("orgaAjoutEvenement.html", festival_actif=festivalActif, nom_saisi=nom, lieux=lieux)
        if not evenementDansPlageHoraire(dateDebut, duree, festivalActif):
            flash("L'événement doit se dérouler entre 08:00 et 04:00 le lendemain, et finir au plus tard à 04:00.", "danger")
            return render_template("orgaAjoutEvenement.html", festival_actif=festivalActif, nom_saisi=nom, lieux=lieux)
        try:
            nouveau = Evenement( id_evenement=None, nom_evenement=nom, date_debut_evenement=dateDebut, duree=duree, est_gratuit=estGratuit, necessite_preinscription=necessitePreinscription, est_public=estPublic, id_lieu=idLieu if idLieu else None)
            db.session.add(nouveau)
            db.session.flush()
            db.session.add(Se_derouler(id_evenement=nouveau.id_evenement, id_festival=festivalActif.id_festival))
            invalider_tous_caches_recommandations()
            db.session.commit()
            flash("L'événement a bien été ajouté.", "success")
            return redirect(url_for('organisateur.evenements'))
        except Exception:
            db.session.rollback()
            flash("Erreur lors de l'ajout de l'événement.", "danger")
    return render_template("orgaAjoutEvenement.html", festival_actif=festivalActif, nom_saisi=nomPre, lieux=lieux)

@organisateur_bp.route('/organisateur/evenements/modifier/<int:id_evenement>/', methods=['GET', 'POST'])
def modifierEvenement(id_evenement):
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    evenement = db.session.get(Evenement, id_evenement)
    lienFestival = db.session.get(Se_derouler, (id_evenement, festivalActif.id_festival)) if evenement else None
    if not evenement or not lienFestival:
        flash("Événement introuvable pour ce festival.", "warning")
        return redirect(url_for('organisateur.evenements'))
    lieux = db.session.execute(db.select(Lieu)).scalars().all()
    if request.method == 'POST':
        nom = request.form.get('nom_evenement', '').strip()
        dateDebut = parserDateTps(request.form.get('date_debut_evenement'))
        duree = parserTemps(request.form.get('duree'))
        idLieu = request.form.get('id_lieu', type=int)
        if not nom:
            flash("Le nom de l'événement est obligatoire.", "danger")
            return render_template("orgaModifEvenement.html", festival_actif=festivalActif, evenement=evenement, lieux=lieux)
        debutCible = dateDebut or evenement.date_debut_evenement
        dureeCible = duree or evenement.duree
        horaireModifie = (
            dateDebut != evenement.date_debut_evenement
            or duree != evenement.duree
        )
        if horaireModifie and not evenementDansPlageHoraire(debutCible, dureeCible, festivalActif):
            flash("L'événement doit se dérouler entre 08:00 et 04:00 le lendemain, et finir au plus tard à 04:00.", "danger")
            return render_template("orgaModifEvenement.html", festival_actif=festivalActif, evenement=evenement, lieux=lieux)
        try:
            evenement.nom_evenement = nom
            if dateDebut:
                evenement.date_debut_evenement = dateDebut
            if duree:
                evenement.duree = duree
            evenement.id_lieu = idLieu if idLieu else None
            evenement.est_gratuit = bool(request.form.get('est_gratuit'))
            evenement.necessite_preinscription = bool(request.form.get('necessite_preinscription'))
            evenement.est_public = bool(request.form.get('est_public'))
            invalider_tous_caches_recommandations()
            db.session.commit()
            flash("L'événement a bien été modifié.", "success")
            return redirect(url_for('organisateur.evenements'))
        except Exception:
            db.session.rollback()
            flash("Erreur lors de la modification de l'événement.", "danger")
    return render_template("orgaModifEvenement.html", festival_actif=festivalActif, evenement=evenement, lieux=lieux)

@organisateur_bp.route('/organisateur/evenements/supprimer/<int:id_evenement>/', methods=['POST'])
def supprimerEvenement(id_evenement):
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    evenement = db.session.get(Evenement, id_evenement)
    lienFestival = db.session.get(Se_derouler, (id_evenement, festivalActif.id_festival)) if evenement else None
    if evenement and lienFestival:
        try:
            db.session.delete(lienFestival)
            db.session.delete(evenement)
            invalider_tous_caches_recommandations()
            db.session.commit()
            flash("L'événement a bien été supprimé.", "success")
        except Exception:
            db.session.rollback()
            flash("Impossible de supprimer cet événement.", "danger")
    else:
        flash("Événement introuvable pour ce festival.", "warning")
    return redirect(url_for('organisateur.evenements'))

@organisateur_bp.route('/organisateur/groupes/')
def groupes():
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    req = ( db.select(Groupe) .join(Participer, Participer.id_groupe == Groupe.id_groupe) .filter(Participer.id_festival == festivalActif.id_festival))
    listeGroupes = db.session.execute(req).scalars().all()
    return render_template( "groupes.html", title="Administration des groupes", festival_actif=festivalActif, groupes=listeGroupes)

@organisateur_bp.route('/organisateur/groupes/modifier/<int:id_groupe>/', methods=['GET', 'POST'])
def modifierGroupe(id_groupe):
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    groupe = db.session.get(Groupe, id_groupe)
    lienPart = db.session.get(Participer, (festivalActif.id_festival, id_groupe)) if groupe else None
    if not groupe or not lienPart:
        flash("Groupe introuvable pour ce festival.", "warning")
        return redirect(url_for('organisateur.groupes'))
    if request.method == 'POST':
        nom = request.form.get('nom_groupe', '').strip()
        if not nom:
            flash("Le nom du groupe est obligatoire.", "danger")
            return render_template("orgaModifGroupe.html", festival_actif=festivalActif, groupe=groupe)
        try:
            groupe.nom_groupe = nom
            groupe.email_groupe = request.form.get('email_groupe', '').strip()
            groupe.description_groupe = request.form.get('description_groupe', '').strip()
            groupe.photos_groupe = request.form.get('photos_groupe', '').strip()
            groupe.lien_reseaux_grp = request.form.get('lien_reseaux_grp', '').strip()
            groupe.lien_videos_grp = request.form.get('lien_videos_grp', '').strip()
            db.session.commit()
            flash("Le groupe a bien été modifié.", "success")
            return redirect(url_for('organisateur.groupes'))
        except Exception:
            db.session.rollback()
            flash("Erreur lors de la modification du groupe.", "danger")
    return render_template("orgaModifGroupe.html", festival_actif=festivalActif, groupe=groupe)

@organisateur_bp.route('/organisateur/groupes/supprimer/<int:id_groupe>/', methods=['POST'])
def supprimerGroupe(id_groupe):
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    groupe = db.session.get(Groupe, id_groupe)
    lienPart = db.session.get(Participer, (festivalActif.id_festival, id_groupe)) if groupe else None
    if groupe and lienPart:
        try:
            db.session.delete(lienPart)
            invalider_tous_caches_recommandations()
            db.session.commit()
            flash("Le groupe a bien été retiré de ce festival.", "success")
        except Exception:
            db.session.rollback()
            flash("Impossible de retirer ce groupe du festival.", "danger")
    else:
        flash("Groupe introuvable pour ce festival.", "warning")
    return redirect(url_for('organisateur.groupes'))

@organisateur_bp.route('/organisateur/planning/')
def planning():
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage
    req = ( db.select(Evenement) .join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement) .filter(Se_derouler.id_festival == festivalActif.id_festival))
    evenements = [ev for ev in db.session.execute(req).scalars().all() if ev.date_debut_evenement]
    dateDebutFest = festivalActif.date_debut_festival
    dateFinFest = festivalActif.date_fin_festival
    if dateDebutFest and dateFinFest and dateFinFest < dateDebutFest:
        dateFinFest = dateDebutFest
    lundiMin = (dateDebutFest - timedelta(days=dateDebutFest.weekday())) if dateDebutFest else None
    lundiMax = (dateFinFest - timedelta(days=dateFinFest.weekday())) if dateFinFest else None
    semaineStr = request.args.get('semaine', '').strip()
    dateRef = None
    if semaineStr:
        try:
            dateRef = datetime.strptime(semaineStr, "%Y-%m-%d").date()
        except ValueError:
            dateRef = None
    if not dateRef:
        if dateDebutFest:
            dateRef = dateDebutFest
        elif evenements:
            dateRef = min(ev.date_debut_evenement.date() for ev in evenements)
        else:
            dateRef = date.today()
    lundi = dateRef - timedelta(days=dateRef.weekday())
    if lundiMin and lundi < lundiMin:
        lundi = lundiMin
    if lundiMax and lundi > lundiMax:
        lundi = lundiMax
    peutReculer = (lundi > lundiMin) if lundiMin else True
    peutAvancer = (lundi < lundiMax) if lundiMax else True
    semainePrec = (lundi - timedelta(days=7)).isoformat() if peutReculer else None
    semaineSuiv = (lundi + timedelta(days=7)).isoformat() if peutAvancer else None
    nomsJours = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
    joursSemaine = []
    for idx in range(7):
        d = lundi + timedelta(days=idx)
        dansFestival = True
        if dateDebutFest and d < dateDebutFest:
            dansFestival = False
        if dateFinFest and d > dateFinFest:
            dansFestival = False
        joursSemaine.append({ "date": d, "date_iso": d.isoformat(), "label": f"{nomsJours[idx]} {d.strftime('%d/%m')}", "dans_festival": dansFestival})
    evenementsPlanning = []
    for ev in evenements:
        debut = ev.date_debut_evenement
        dureeMin = dureeEnMinutes(ev.duree)
        fin = debut + timedelta(minutes=dureeMin)
        datePlanning, minutesPlanning = dateEtMinutesPlanning(debut)
        groupesIds = [sp.id_groupe for sp in ev.se_produire]
        groupesNoms = [sp.groupe.nom_groupe for sp in ev.se_produire if sp.groupe]
        evenementsPlanning.append({ "id_evenement": ev.id_evenement, "nom_evenement": ev.nom_evenement, "date_iso": datePlanning.isoformat(), "heure_debut_min": minutesPlanning, "duree_min": dureeMin, "heure_texte": f"{debut.strftime('%H:%M')} - {fin.strftime('%H:%M')}", "id_lieu": ev.id_lieu, "nom_lieu": ev.lieu.nom_lieu if ev.lieu else "Lieu non défini", "groupes_ids": groupesIds, "groupes_noms": ", ".join(groupesNoms), "url_modif": url_for('organisateur.modifierEvenement', id_evenement=ev.id_evenement)})
    return render_template( "planning.html", title="Administration du planning", festival_actif=festivalActif, jours_semaine=joursSemaine, semaine_prec=semainePrec, semaine_suiv=semaineSuiv, peut_reculer=peutReculer, peut_avancer=peutAvancer, evenements_planning=evenementsPlanning)

@organisateur_bp.route('/organisateur/planning/deplacer/', methods=['POST'])
def deplacerEvenementPlanning():
    _, festivalActif, reponseBlocage = recupFestActif(estJson=True)
    if reponseBlocage:
        return reponseBlocage
    data = request.get_json(silent=True) or {}
    idEv = data.get('id_evenement')
    minutesDebut = data.get('minutes_debut')
    datePlanningStr = data.get('date_iso')
    if idEv is None or minutesDebut is None or not datePlanningStr:
        return jsonify({"ok": False, "message": "Données manquantes."}), 400
    ev = db.session.get(Evenement, int(idEv))
    lienFestival = db.session.get(Se_derouler, (int(idEv), festivalActif.id_festival)) if ev else None
    if not ev or not lienFestival or not ev.date_debut_evenement:
        return jsonify({"ok": False, "message": "Événement introuvable pour ce festival."}), 404
    try:
        minutesDebut = int(minutesDebut)
        jourFixe = date.fromisoformat(datePlanningStr)
    except (TypeError, ValueError):
        return jsonify({"ok": False, "message": "Date ou heure invalide."}), 400
    dureeMin = dureeEnMinutes(ev.duree)
    if minutesDebut < 0 or (minutesDebut + dureeMin) > 20 * 60:
        return jsonify({"ok": False, "message": "L'événement doit se dérouler entre 08:00 et 04:00 le lendemain, et finir au plus tard à 04:00."}), 400
    if festivalActif.date_debut_festival and jourFixe < festivalActif.date_debut_festival:
        return jsonify({"ok": False, "message": "Date antérieure au début du festival."}), 400
    if festivalActif.date_fin_festival and jourFixe > festivalActif.date_fin_festival:
        return jsonify({"ok": False, "message": "Date postérieure à la fin du festival."}), 400
    nouveauDebut = datetime.combine(jourFixe, time(8, 0)) + timedelta(minutes=minutesDebut)
    nouvelleFin = nouveauDebut + timedelta(minutes=dureeMin)
    debutBloc, finBloc = plageTotaleEvenement(ev, nouveauDebut)
    groupesEv = {sp.id_groupe for sp in ev.se_produire}
    autres = db.session.execute( db.select(Evenement) .join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement) .filter( Se_derouler.id_festival == festivalActif.id_festival, Evenement.id_evenement != ev.id_evenement)).scalars().all()
    for autre in autres:
        if not autre.date_debut_evenement:
            continue
        autreDebut, autreFin = plageTotaleEvenement(autre)
        if not ((debutBloc < autreFin) and (finBloc > autreDebut)):
            continue
        if ev.id_lieu and autre.id_lieu and ev.id_lieu == autre.id_lieu:
            nomLieu = ev.lieu.nom_lieu if ev.lieu else "ce lieu"
            return jsonify({ "ok": False, "message": f"Empiètement interdit : « {autre.nom_evenement} » occupe déjà {nomLieu} sur ce créneau."}), 409
        groupesAutre = {sp.id_groupe for sp in autre.se_produire}
        if groupesEv.intersection(groupesAutre):
            return jsonify({ "ok": False, "message": f"Empiètement interdit : un groupe joue déjà dans « {autre.nom_evenement} » sur ce créneau."}), 409
    try:
        ev.date_debut_evenement = nouveauDebut
        invalider_tous_caches_recommandations()
        db.session.commit()
        return jsonify({ "ok": True, "heure_texte": f"{nouveauDebut.strftime('%H:%M')} - {nouvelleFin.strftime('%H:%M')}", "minutes_debut": minutesDebut})
    except Exception:
        db.session.rollback()
        return jsonify({"ok": False, "message": "Erreur lors de la sauvegarde en base de données."}), 500

@organisateur_bp.route('/organisateur/compte/')
def compte():
    viderPopUpMsg()
    festivals = getFestivalsOrganisateur()
    festivalActif = getFestivalActuel(festivals)
    return render_template("compteOrganisateur.html", title="Administration du compte", festival_actif=festivalActif)

@organisateur_bp.route('/organisateur/compte/email/', methods=['GET', 'POST'])
def changerEmail():
    viderPopUpMsg()
    utilisateur = db.session.get(Utilisateur, current_user.get_id()) if current_user.is_authenticated else None
    if not utilisateur:
        flash("Compte introuvable.", "danger")
        return redirect(url_for('organisateur.compte'))
    if request.method == 'POST':
        nouvelEmail = request.form.get('email_user', '').strip()
        if not nouvelEmail:
            flash("L'adresse e-mail est obligatoire.", "danger")
            return render_template("orgaModifEmail.html", utilisateur=utilisateur)
        if nouvelEmail != utilisateur.email_user:
            existant = db.session.execute( db.select(Utilisateur).filter(Utilisateur.email_user == nouvelEmail)).scalar_one_or_none()
            if existant:
                flash("Cette adresse e-mail est déjà utilisée.", "danger")
                return render_template("orgaModifEmail.html", utilisateur=utilisateur, email_saisi=nouvelEmail)
            try:
                utilisateur.email_user = nouvelEmail
                db.session.commit()
                flash("Votre adresse e-mail a bien été mise à jour.", "success")
                return redirect(url_for('organisateur.compte'))
            except Exception:
                db.session.rollback()
                flash("Impossible de modifier l'adresse e-mail.", "danger")
        return redirect(url_for('organisateur.compte'))
    return render_template("orgaModifEmail.html", utilisateur=utilisateur)

@organisateur_bp.route('/organisateur/compte/mdp/', methods=['GET', 'POST'])
def changerMdp():
    viderPopUpMsg()
    utilisateur = db.session.get(Utilisateur, current_user.get_id()) if current_user.is_authenticated else None
    if not utilisateur:
        flash("Compte introuvable.", "danger")
        return redirect(url_for('organisateur.compte'))
    if request.method == 'POST':
        nouveauMdp = request.form.get('mdp_user', '').strip()
        if not nouveauMdp:
            flash("Le nouveau mot de passe est obligatoire.", "danger")
            return render_template("orgaModifMdp.html", utilisateur=utilisateur)
        try:
            utilisateur.mdp_user = nouveauMdp
            db.session.commit()
            flash("Votre mot de passe a bien été modifié.", "success")
            return redirect(url_for('organisateur.compte'))
        except Exception:
            db.session.rollback()
            flash("Erreur lors de la modification du mot de passe.", "danger")
    return render_template("orgaModifMdp.html", utilisateur=utilisateur)

@organisateur_bp.route('/organisateur/compte/supprimer/', methods=['POST'])
def supprimerCompte():
    utilisateur = db.session.get(Utilisateur, current_user.get_id()) if current_user.is_authenticated else None
    if utilisateur:
        try:
            logout_user()
            db.session.delete(utilisateur)
            db.session.commit()
            flash("Votre compte a bien été supprimé.", "success")
            return redirect(url_for('organisateur.accueil'))
        except Exception:
            db.session.rollback()
            flash("Impossible de supprimer le compte.", "danger")
    return redirect(url_for('organisateur.compte'))

@organisateur_bp.route('/organisateur/hebergements/attribution/')
def attribuerHebergementPage():
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage

    dateStr = request.args.get('date', '').strip()
    if dateStr:
        try:
            dateSelectionnee = date.fromisoformat(dateStr)
        except ValueError:
            flash("La date sélectionnée est invalide.", "warning")
            dateSelectionnee = festivalActif.date_debut_festival or date.today()
    else:
        dateSelectionnee = festivalActif.date_debut_festival or date.today()

    if (
        festivalActif.date_debut_festival
        and dateSelectionnee < festivalActif.date_debut_festival
    ) or (
        festivalActif.date_fin_festival
        and dateSelectionnee > festivalActif.date_fin_festival
    ):
        flash("La date doit être comprise dans la période du festival.", "warning")
        dateSelectionnee = festivalActif.date_debut_festival or date.today()

    reqGroupes = (db.select(Groupe).join(Participer, Participer.id_groupe == Groupe.id_groupe).filter(Participer.id_festival == festivalActif.id_festival))
    groupes = db.session.execute(reqGroupes).scalars().all()
    hebergements = db.session.execute(db.select(Hebergement)).scalars().all()

    affectations = db.session.execute(
        db.select(Affectation_Hebergement).where(
            Affectation_Hebergement.date_hebergement == dateSelectionnee
        )
    ).scalars().all()
    affectationsParGroupe = {
        str(affectation.id_groupe): {
            "id_hebergement": affectation.id_hebergement,
            "nom_hebergement": affectation.hebergement.nom_hebergement,
        }
        for affectation in affectations
    }

    placesOccupees = {}
    for affectation in affectations:
        groupeAffecte = affectation.groupe
        if groupeAffecte:
            nbMembres = max(len(groupeAffecte.appartenances), 1)
            placesOccupees[affectation.id_hebergement] = (
                placesOccupees.get(affectation.id_hebergement, 0) + nbMembres
            )

    anciennesAffectations = db.session.execute(
        db.select(habiter).order_by(habiter.id_groupe, habiter.id_hebergement)
    ).scalars().all()
    anciensGroupesIds = sorted({str(lien.id_groupe) for lien in anciennesAffectations})
    anciensHebergementsIds = sorted({
        str(lien.id_hebergement) for lien in anciennesAffectations
    })

    groupeSelId = request.args.get('id_groupe', type=int)
    if not groupeSelId and groupes:
        groupeSelId = groupes[0].id_groupe

    return render_template(
        "orgaAttribHebergement.html",
        title="Attribution des hébergements",
        festival_actif=festivalActif,
        groupes=groupes,
        hebergements=hebergements,
        affectations_par_groupe=affectationsParGroupe,
        places_occupees=placesOccupees,
        anciennes_affectations=anciennesAffectations,
        anciens_groupes_ids=anciensGroupesIds,
        anciens_hebergements_ids=anciensHebergementsIds,
        date_selectionnee=dateSelectionnee,
        groupe_selectionne_id=groupeSelId,
    )

@organisateur_bp.route('/organisateur/hebergements/attribuer/', methods=['POST'])
def attribuerHebergementGroupe():
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage

    idGroupe = request.form.get('id_groupe', type=int)
    idHebergement = request.form.get('id_hebergement', type=int)
    dateStr = request.form.get('date_hebergement', '').strip()
    try:
        dateHebergement = date.fromisoformat(dateStr)
    except ValueError:
        flash("Veuillez sélectionner une date d'hébergement valide.", "danger")
        return redirect(url_for('organisateur.attribuerHebergementPage'))

    lienPart = db.session.get(Participer, (festivalActif.id_festival, idGroupe)) if idGroupe else None
    hebergement = db.session.execute(
        db.select(Hebergement)
        .where(Hebergement.id_hebergement == idHebergement)
        .with_for_update()
    ).scalar_one_or_none() if idHebergement else None
    groupe = db.session.get(Groupe, idGroupe) if idGroupe else None

    if not lienPart or not hebergement or not groupe:
        flash("Groupe ou hébergement invalide pour ce festival.", "warning")
        return redirect(url_for(
            'organisateur.attribuerHebergementPage',
            id_groupe=idGroupe,
            date=dateStr,
        ))

    if (
        festivalActif.date_debut_festival
        and dateHebergement < festivalActif.date_debut_festival
    ) or (
        festivalActif.date_fin_festival
        and dateHebergement > festivalActif.date_fin_festival
    ):
        flash("La date doit être comprise dans la période du festival.", "danger")
        return redirect(url_for(
            'organisateur.attribuerHebergementPage',
            id_groupe=idGroupe,
            date=dateStr,
        ))

    ancienneAffectation = db.session.execute(
        db.select(habiter).where(habiter.id_groupe == idGroupe)
    ).scalars().first()
    if ancienneAffectation:
        flash(
            "Ce groupe possède une ancienne affectation sans date. "
            "Retirez-la avant de créer ses affectations journalières.",
            "warning",
        )
        return redirect(url_for(
            'organisateur.attribuerHebergementPage',
            id_groupe=idGroupe,
            date=dateStr,
        ))

    ancienneOccupation = db.session.execute(
        db.select(habiter).where(habiter.id_hebergement == idHebergement)
    ).scalars().first()
    if ancienneOccupation:
        flash(
            "Cet hébergement possède une ancienne affectation sans date. "
            "Retirez-la avant de créer des affectations journalières.",
            "warning",
        )
        return redirect(url_for(
            'organisateur.attribuerHebergementPage',
            id_groupe=idGroupe,
            date=dateStr,
        ))

    existante = db.session.get(Affectation_Hebergement, (idGroupe, dateHebergement))
    if existante:
        flash(
            f"Ce groupe est déjà affecté à « {existante.hebergement.nom_hebergement} » "
            f"le {dateHebergement.strftime('%d/%m/%Y')}.",
            "warning",
        )
        return redirect(url_for(
            'organisateur.attribuerHebergementPage',
            id_groupe=idGroupe,
            date=dateStr,
        ))

    groupesAffectes = db.session.execute(
        db.select(Groupe)
        .join(
            Affectation_Hebergement,
            Affectation_Hebergement.id_groupe == Groupe.id_groupe,
        )
        .where(
            Affectation_Hebergement.id_hebergement == idHebergement,
            Affectation_Hebergement.date_hebergement == dateHebergement,
        )
    ).scalars().unique().all()
    nbPersonnesDeja = sum(max(len(g.appartenances), 1) for g in groupesAffectes)
    nbPersonnesNouveau = max(len(groupe.appartenances), 1)

    if (
        hebergement.capacite_max is not None
        and nbPersonnesDeja + nbPersonnesNouveau > hebergement.capacite_max
    ):
        placesRestantes = max(hebergement.capacite_max - nbPersonnesDeja, 0)
        flash(
            f"Capacité insuffisante le {dateHebergement.strftime('%d/%m/%Y')} : "
            f"« {hebergement.nom_hebergement} » dispose de {placesRestantes} place(s) "
            f"et le groupe en demande {nbPersonnesNouveau}.",
            "danger",
        )
        return redirect(url_for(
            'organisateur.attribuerHebergementPage',
            id_groupe=idGroupe,
            date=dateStr,
        ))

    try:
        db.session.add(
            Affectation_Hebergement(
                id_groupe=idGroupe,
                id_hebergement=idHebergement,
                date_hebergement=dateHebergement,
            )
        )
        db.session.commit()
        flash(
            f"Hébergement attribué à « {groupe.nom_groupe} » "
            f"pour le {dateHebergement.strftime('%d/%m/%Y')}.",
            "success",
        )
    except IntegrityError:
        db.session.rollback()
        flash("Ce groupe possède déjà un hébergement pour cette date.", "warning")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Erreur lors de l'attribution de l'hébergement.", "danger")

    return redirect(url_for(
        'organisateur.attribuerHebergementPage',
        id_groupe=idGroupe,
        date=dateStr,
    ))


@organisateur_bp.route('/organisateur/hebergements/retirer/', methods=['POST'])
def retirerHebergementGroupe():
    _, _, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage

    idGroupe = request.form.get('id_groupe', type=int)
    idHebergement = request.form.get('id_hebergement', type=int)
    dateStr = request.form.get('date_hebergement', '').strip()
    if dateStr:
        try:
            dateHebergement = date.fromisoformat(dateStr)
        except ValueError:
            flash("La date d'hébergement est invalide.", "danger")
            return redirect(url_for('organisateur.attribuerHebergementPage'))
        lien = (
            db.session.get(Affectation_Hebergement, (idGroupe, dateHebergement))
            if idGroupe
            else None
        )
        if lien and lien.id_hebergement != idHebergement:
            lien = None
    else:
        lien = (
            db.session.get(habiter, (idGroupe, idHebergement))
            if idGroupe and idHebergement
            else None
        )
    if lien:
        try:
            db.session.delete(lien)
            db.session.commit()
            if dateStr:
                flash(
                    f"Hébergement retiré pour le {dateHebergement.strftime('%d/%m/%Y')}.",
                    "success",
                )
            else:
                flash("Ancienne affectation sans date retirée.", "success")
        except SQLAlchemyError:
            db.session.rollback()
            flash("Impossible de retirer cet hébergement.", "danger")
    else:
        flash("Affectation introuvable.", "warning")
    return redirect(url_for(
        'organisateur.attribuerHebergementPage',
        id_groupe=idGroupe,
        date=dateStr or None,
    ))

@organisateur_bp.route('/organisateur/evenements/attribution/')
def attribuerEvenementPage():
    viderPopUpMsg()
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage

    reqGroupes = ( db.select(Groupe) .join(Participer, Participer.id_groupe == Groupe.id_groupe) .filter(Participer.id_festival == festivalActif.id_festival))
    groupes = db.session.execute(reqGroupes).scalars().all()

    reqEvenements = ( db.select(Evenement) .join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement) .filter(Se_derouler.id_festival == festivalActif.id_festival) .order_by(Evenement.date_debut_evenement.asc()))
    evenements = db.session.execute(reqEvenements).scalars().all()

    idsEvents = [e.id_evenement for e in evenements]
    liens = []
    if idsEvents:
        liens = db.session.execute(db.select(Se_produire).filter(Se_produire.id_evenement.in_(idsEvents))).scalars().all()

    liensExistants = [f"{l.id_groupe}_{l.id_evenement}" for l in liens]

    eventsData = []
    for ev in evenements:
        if ev.date_debut_evenement:
            debut, fin = plageTotaleEvenement(ev)
            eventsData.append({ "id": ev.id_evenement, "nom": ev.nom_evenement, "debut": debut.isoformat(), "fin": fin.isoformat(), "debut_base": ev.date_debut_evenement.isoformat(), "duree_min": dureeEnMinutes(ev.duree)})
        else:
            eventsData.append({ "id": ev.id_evenement, "nom": ev.nom_evenement, "debut": None, "fin": None, "debut_base": None, "duree_min": dureeEnMinutes(ev.duree)})

    groupeSelId = request.args.get('id_groupe', type=int)
    if not groupeSelId and groupes:
        groupeSelId = groupes[0].id_groupe

    return render_template( "orgaAttribEvenement.html", title="Attribution des événements", festival_actif=festivalActif, groupes=groupes, evenements=evenements, liens_existants=liensExistants, events_data=eventsData, groupe_selectionne_id=groupeSelId)


@organisateur_bp.route('/organisateur/evenements/attribuer/', methods=['POST'])
def attribuerEvenementGroupe():
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage

    idGroupe = request.form.get('id_groupe', type=int)
    idEvenement = request.form.get('id_evenement', type=int)
    tempsMontage = parserTemps(request.form.get('temps_montage')) or time(0, 0)
    tempsDemontage = parserTemps(request.form.get('temps_demontage')) or time(0, 0)

    lienPart = db.session.get(Participer, (festivalActif.id_festival, idGroupe)) if idGroupe else None
    lienFest = db.session.get(Se_derouler, (idEvenement, festivalActif.id_festival)) if idEvenement else None
    evenement = db.session.get(Evenement, idEvenement) if idEvenement else None
    groupe = db.session.get(Groupe, idGroupe) if idGroupe else None

    if not lienPart or not lienFest or not evenement or not groupe:
        flash("Groupe ou événement invalide pour ce festival.", "warning")
        return redirect(url_for('organisateur.attribuerEvenementPage'))

    existant = db.session.get(Se_produire, (idGroupe, idEvenement))
    if existant:
        flash("Ce groupe est déjà attribué à cet événement.", "warning")
        return redirect(url_for('organisateur.attribuerEvenementPage', id_groupe=idGroupe))

    # Verification si les events se chevauchent pour le même groupe
    if evenement.date_debut_evenement:
        debutCible, finCible = plageTotaleEvenement(evenement)
        debutAvecMontage = evenement.date_debut_evenement - timedelta(minutes=dureeEnMinutes(tempsMontage))
        finAvecDemontage = evenement.date_debut_evenement + timedelta(
            minutes=dureeEnMinutes(evenement.duree) + dureeEnMinutes(tempsDemontage)
        )
        debutCible = min(debutCible, debutAvecMontage)
        finCible = max(finCible, finAvecDemontage)

        autresParticipations = db.session.execute(
            db.select(Se_produire).filter(Se_produire.id_groupe == idGroupe)
        ).scalars().all()

        for sp in autresParticipations:
            autreEv = sp.evenement
            if not autreEv or not autreEv.date_debut_evenement:
                continue
            debutAutre, finAutre = plageTotaleEvenement(autreEv)
            if (debutCible < finAutre) and (finCible > debutAutre):
                flash(
                    f"Chevauchement interdit ! Le groupe « {groupe.nom_groupe} » joue déjà dans "
                    f"« {autreEv.nom_evenement} » ({autreEv.date_debut_evenement.strftime('%d/%m %H:%M')}) sur ce créneau.",
                    "danger"
                )
                return redirect(url_for('organisateur.attribuerEvenementPage', id_groupe=idGroupe))
    try:
        nouvelleAttr = Se_produire( id_groupe=idGroupe, id_evenement=idEvenement, temps_montage=tempsMontage, temps_demontage=tempsDemontage)
        db.session.add(nouvelleAttr)
        invalider_tous_caches_recommandations()
        db.session.commit()
        flash(f"Événement « {evenement.nom_evenement} » attribué à « {groupe.nom_groupe} ».", "success")
    except Exception:
        db.session.rollback()
        flash("Erreur lors de l'attribution de l'événement.", "danger")

    return redirect(url_for('organisateur.attribuerEvenementPage', id_groupe=idGroupe))


@organisateur_bp.route('/organisateur/evenements/retirer/', methods=['POST'])
def retirerEvenementGroupe():
    _, festivalActif, reponseBlocage = recupFestActif()
    if reponseBlocage:
        return reponseBlocage

    idGroupe = request.form.get('id_groupe', type=int)
    idEvenement = request.form.get('id_evenement', type=int)

    lien = db.session.get(Se_produire, (idGroupe, idEvenement)) if (idGroupe and idEvenement) else None
    if lien:
        try:
            db.session.delete(lien)
            invalider_tous_caches_recommandations()
            db.session.commit()
            flash("L'événement a été retiré du groupe.", "success")
        except Exception:
            db.session.rollback()
            flash("Impossible de retirer cet événement.", "danger")

    return redirect(url_for('organisateur.attribuerEvenementPage', id_groupe=idGroupe))