from functools import wraps
from datetime import date, datetime, timedelta

from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from ..app import db
from ..models import *
from ..recommandation import calculer_score_groupe
from . import client_bp


def client_required(view):
    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):
        if current_user.id_role != 4:
            abort(403)
        return view(*args, **kwargs)

    return wrapped_view


@client_bp.route("/client/")
@client_required
def accueil():
    festivals = db.session.execute(db.select(Festival).order_by(Festival.date_debut_festival)).scalars().all()
    evenements_recommandes = _recommander_evenements(current_user.email_user, festivals)
    return render_template("accueilClient.html",title="Espace client",festivals=festivals,evenements_recommandes=evenements_recommandes)

def _recommander_evenements(email_user, festivals):
    festivals_achetes = set(db.session.execute(db.select(Billet.id_festival).where(Billet.email_user == email_user)).scalars().all())
    groupes_favoris = set(db.session.execute(db.select(Enregistrer_favoris.id_groupe).where(Enregistrer_favoris.email_user == email_user)).scalars().all())
    if not festivals_achetes or not groupes_favoris:
        return []

    festivals_par_id = {
        festival.id_festival: festival for festival in festivals
        if festival.id_festival in festivals_achetes
    }
    festivals_achetes.intersection_update(festivals_par_id)
    if not festivals_achetes:
        return []
    styles = db.session.execute(db.select(Style_musical)).scalars().all()
    styles_par_id = {style.id_style_musical: style for style in styles}
    preferences_styles = {
        preference.id_style_musical: preference.coefficient
        for preference in db.session.execute(db.select(Preference_Style).where(Preference_Style.email_user == email_user)).scalars().all()
    }
    artistes_favoris = db.session.execute(db.select(Groupe).where(Groupe.id_groupe.in_(groupes_favoris))).scalars().all()
    for artiste in artistes_favoris:
        for association in artiste.avoir_type:
            id_style = association.id_style_musical
            styles_visites = set()
            est_style_direct = True
            while ( id_style is not None and id_style in styles_par_id and id_style not in styles_visites):
                styles_visites.add(id_style)
                preferences_styles.setdefault(id_style, 2.0 if est_style_direct else 1.25)
                est_style_direct = False
                id_style = styles_par_id[id_style].id_style_parent

    preferences_groupes = {
        preference.id_groupe: preference.note
        for preference in db.session.execute(db.select(Preference_Groupe).where(Preference_Groupe.email_user == email_user)).scalars().all()
    }
    evenements_candidats = db.session.execute(db.select(Evenement).join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement).where(Se_derouler.id_festival.in_(festivals_achetes),Evenement.est_public.is_(True),Evenement.date_debut_evenement.is_not(None),)).scalars().unique().all()

    recommandations = []
    for evenement in evenements_candidats:
        artistes_programmes = [
            association.groupe
            for association in evenement.se_produire
            if association.groupe
        ]
        if not artistes_programmes:
            continue
        scores_artistes = {
            artiste.id_groupe: calculer_score_groupe(artiste,preferences_styles,preferences_groupes,styles_par_id,)
            for artiste in artistes_programmes
        }
        meilleure_pertinence_artiste = max(scores_artistes.values())
        artistes_favoris_presents = [
            artiste.nom_groupe
            for artiste in artistes_programmes
            if artiste.id_groupe in groupes_favoris
        ]
        if meilleure_pertinence_artiste <= 0 and not artistes_favoris_presents:
            continue
        score_evenement = meilleure_pertinence_artiste
        if artistes_favoris_presents:
            score_evenement += 100
        artistes_similaires = [
            artiste.nom_groupe
            for artiste in artistes_programmes
            if scores_artistes[artiste.id_groupe] == meilleure_pertinence_artiste
        ]
        festivals_evenement = sorted({
            lien.id_festival for lien in evenement.se_derouler
            if lien.id_festival in festivals_par_id
        })
        recommandations.append({
            "evenement": evenement,
            "score": score_evenement,
            "artistes_favoris": list(dict.fromkeys(artistes_favoris_presents)),
            "artistes_similaires": list(dict.fromkeys(artistes_similaires)),
            "festivals": [
                festivals_par_id[id_festival].nom_festival
                for id_festival in festivals_evenement
            ],
            "festival_id": festivals_evenement[0],
        })
    recommandations.sort(
        key=lambda recommendation: (-recommendation["score"],recommendation["evenement"].date_debut_evenement,recommendation["evenement"].id_evenement)
    )
    return recommandations[:6]


def _duree_evenement_minutes(evenement):
    if not evenement.duree:
        return 60
    return evenement.duree.hour * 60 + evenement.duree.minute


def _evenements_planifies(id_festival):
    return db.session.execute(
        db.select(Evenement)
        .join(Planning_Client,Planning_Client.id_evenement == Evenement.id_evenement)
        .join(Se_derouler,Se_derouler.id_evenement == Evenement.id_evenement)
        .where(Planning_Client.email_user == current_user.email_user,Planning_Client.id_festival == id_festival,Se_derouler.id_festival == id_festival)
        .order_by(Evenement.date_debut_evenement)
    ).scalars().all()


def _conflits_evenement(evenement, evenements_planifies):
    if not evenement.date_debut_evenement:
        return []
    debut = evenement.date_debut_evenement
    fin = debut + timedelta(minutes=_duree_evenement_minutes(evenement))
    conflits = []
    for autre in evenements_planifies:
        if not autre.date_debut_evenement:
            continue
        autre_debut = autre.date_debut_evenement
        autre_fin = autre_debut + timedelta(minutes=_duree_evenement_minutes(autre))
        if debut < autre_fin and autre_debut < fin:
            conflits.append(autre)
    return conflits


def _evenement_pour_festival(id_evenement, id_festival):
    return db.session.scalar(db.select(Evenement).join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement).where(Evenement.id_evenement == id_evenement,Evenement.est_public.is_(True),Evenement.date_debut_evenement.is_not(None),Se_derouler.id_festival == id_festival,))


def _rendre_planning_client(id_festival=None, semaine_str="", conflit=None):
    festivals = db.session.execute(
        db.select(Festival).order_by(Festival.date_debut_festival)
    ).scalars().all()
    if not festivals:
        return render_template(
            "evenementsClient.html",
            title="Mon planning",
            festivals=[],
            festival_actif=None,
            jours_semaine=[],
            semaine_prec=None,
            semaine_suiv=None,
            semaine_courante="",
            peut_reculer=False,
            peut_avancer=False,
            evenements_par_jour={},
            evenements_disponibles=[],
            a_evenement_semaine=False,
            conflit=conflit,
        )

    festivals_par_id = {festival.id_festival: festival for festival in festivals}
    festival_actif = festivals_par_id.get(id_festival, festivals[0])
    evenements_planifies = _evenements_planifies(festival_actif.id_festival)
    ids_planifies = {evenement.id_evenement for evenement in evenements_planifies}
    evenements_disponibles = db.session.execute(db.select(Evenement).join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement).where(Se_derouler.id_festival == festival_actif.id_festival,Evenement.est_public.is_(True),Evenement.date_debut_evenement.is_not(None),).order_by(Evenement.date_debut_evenement)).scalars().all()
    evenements_disponibles = [
        evenement for evenement in evenements_disponibles
        if evenement.id_evenement not in ids_planifies
    ]

    dates_evenements = [
        evenement.date_debut_evenement.date()
        for evenement in evenements_planifies + evenements_disponibles
        if evenement.date_debut_evenement
    ]
    date_debut = festival_actif.date_debut_festival or (
        min(dates_evenements) if dates_evenements else date.today()
    )
    date_fin = festival_actif.date_fin_festival or (
        max(dates_evenements) if dates_evenements else date_debut
    )
    if date_fin < date_debut:
        date_fin = date_debut

    lundi_min = date_debut - timedelta(days=date_debut.weekday())
    lundi_max = date_fin - timedelta(days=date_fin.weekday())
    date_ref = None
    if semaine_str:
        try:
            date_ref = datetime.strptime(semaine_str, "%Y-%m-%d").date()
        except ValueError:
            date_ref = None
    date_ref = date_ref or date_debut
    lundi = date_ref - timedelta(days=date_ref.weekday())
    lundi = max(lundi_min, min(lundi, lundi_max))
    peut_reculer = lundi > lundi_min
    peut_avancer = lundi < lundi_max
    semaine_prec = (lundi - timedelta(days=7)).isoformat() if peut_reculer else None
    semaine_suiv = (lundi + timedelta(days=7)).isoformat() if peut_avancer else None

    noms_jours = ("Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche")
    jours_semaine = []
    for index, nom_jour in enumerate(noms_jours):
        jour = lundi + timedelta(days=index)
        jours_semaine.append({
            "date_iso": jour.isoformat(),
            "label": f"{nom_jour} {jour.strftime('%d/%m')}",
            "dans_festival": date_debut <= jour <= date_fin,
        })

    evenements_par_jour = {jour["date_iso"]: [] for jour in jours_semaine}
    for evenement in evenements_planifies:
        debut = evenement.date_debut_evenement
        if not debut or debut.date().isoformat() not in evenements_par_jour:
            continue
        duree_minutes = _duree_evenement_minutes(evenement)
        fin = debut + timedelta(minutes=duree_minutes)
        minutes_debut = debut.hour * 60 + debut.minute
        pixels_par_minute = 0.8
        hauteur_restante = (24 * 60 - minutes_debut) * pixels_par_minute
        evenements_par_jour[debut.date().isoformat()].append({
            "nom": evenement.nom_evenement,
            "heure": f"{debut.strftime('%H:%M')} - {fin.strftime('%H:%M')}",
            "lieu": evenement.lieu.nom_lieu if evenement.lieu else "Lieu non défini",
            "top_px": minutes_debut * pixels_par_minute,
            "height_px": min(
                max(duree_minutes * pixels_par_minute, 28),
                hauteur_restante,
            ),
            "id_evenement": evenement.id_evenement,
        })

    return render_template(
        "evenementsClient.html",
        title="Mon planning",
        festivals=festivals,
        festival_actif=festival_actif,
        jours_semaine=jours_semaine,
        semaine_prec=semaine_prec,
        semaine_suiv=semaine_suiv,
        semaine_courante=lundi.isoformat(),
        a_evenement_semaine=any(evenements_par_jour.values()),
        peut_reculer=peut_reculer,
        peut_avancer=peut_avancer,
        evenements_par_jour=evenements_par_jour,
        evenements_disponibles=evenements_disponibles,
        conflit=conflit,
    )


@client_bp.route("/client/evenements/")
@client_required
def evenements():
    Planning_Client.__table__.create(bind=db.engine, checkfirst=True)
    id_festival = request.args.get("festival", type=int)
    semaine = request.args.get("semaine", "")
    return _rendre_planning_client(id_festival, semaine)


@client_bp.route("/client/evenements/", methods=("POST",))
@client_required
def modifier_planning_evenements():
    Planning_Client.__table__.create(bind=db.engine, checkfirst=True)
    id_festival = request.form.get("id_festival", type=int)
    id_evenement = request.form.get("id_evenement", type=int)
    action = request.form.get("action")
    semaine = request.form.get("semaine", "")
    festival = db.session.get(Festival, id_festival)
    if festival is None:
        flash("Sélectionnez un festival valide.", "danger")
        return redirect(url_for("client.evenements"))

    if action == "supprimer":
        planning = db.session.get(Planning_Client,(current_user.email_user, id_festival, id_evenement))
        if planning:
            db.session.delete(planning)
            db.session.commit()
            flash("L'événement a été retiré de votre planning.", "success")
        else:
            flash("Cet événement n'est pas dans votre planning.", "warning")
        return redirect(url_for("client.evenements",festival=id_festival,semaine=semaine or None))

    evenement = _evenement_pour_festival(id_evenement, id_festival)
    if evenement is None:
        flash("L'événement n'est pas disponible pour ce festival.", "danger")
        return redirect(url_for("client.evenements",festival=id_festival,semaine=semaine or None))

    evenements_planifies = _evenements_planifies(id_festival)
    if action == "resoudre_conflit" and id_evenement in {
        ev.id_evenement for ev in evenements_planifies
    }:
        flash("Cet événement est déjà dans votre planning.", "warning")
        return redirect(url_for("client.evenements",festival=id_festival,semaine=semaine or None))
    if action == "ajouter":
        if evenement.id_evenement in {
            ev.id_evenement for ev in evenements_planifies
        }:
            flash("Cet événement est déjà dans votre planning.", "warning")
        else:
            conflits = _conflits_evenement(evenement, evenements_planifies)
            if conflits:
                return _rendre_planning_client(id_festival,semaine,conflit={"nouveau": evenement, "existants": conflits})
            db.session.add(Planning_Client(email_user=current_user.email_user,id_festival=id_festival,id_evenement=id_evenement))
            db.session.commit()
            flash("L'événement a été ajouté à votre planning.", "success")
        return redirect(url_for("client.evenements",festival=id_festival,semaine=semaine or None))

    if action == "resoudre_conflit":
        conflits = _conflits_evenement(evenement, evenements_planifies)
        garder_id = request.form.get("garder_id", type=int)
        ids_conflits = {ev.id_evenement for ev in conflits}
        if garder_id not in ids_conflits | {evenement.id_evenement}:
            flash("Choisissez un événement à conserver.", "warning")
            return _rendre_planning_client(id_festival,semaine,conflit={"nouveau": evenement, "existants": conflits})
        for evenement_existant in conflits:
            if evenement_existant.id_evenement != garder_id:
                planning = db.session.get(Planning_Client,(current_user.email_user,id_festival,evenement_existant.id_evenement))
                if planning:
                    db.session.delete(planning)
        if garder_id == evenement.id_evenement:
            db.session.add(Planning_Client(email_user=current_user.email_user,id_festival=id_festival,id_evenement=evenement.id_evenement))
        db.session.commit()
        flash("Votre planning a été mis à jour selon votre choix.", "success")
        return redirect(url_for("client.evenements",festival=id_festival,semaine=semaine or None))

    flash("Action de planning inconnue.", "danger")
    return redirect(url_for("client.evenements",festival=id_festival,semaine=semaine or None))


@client_bp.route("/client/billets/", methods=("GET", "POST"))
@client_required
def billets():
    if request.method == "POST":
        id_festival = request.form.get("id_festival", type=int)
        festival = db.session.get(Festival, id_festival)
        if festival is None:
            flash("Le festival demandé est introuvable.", "error")
        else:
            billets_vendus = db.session.scalar(db.select(func.count(Billet.id_billet)).where(Billet.id_festival == festival.id_festival))
            billet_deja_achete = db.session.scalar(db.select(func.count(Billet.id_billet)).where(Billet.id_festival == festival.id_festival,Billet.email_user == current_user.email_user))
            if billet_deja_achete:
                flash("Vous possédez déjà un billet pour ce festival.", "warning")
            elif billets_vendus >= festival.nb_billet_max:
                flash("Ce festival n'a plus de billets disponibles.", "error")
            else:
                prochain_id = db.session.scalar(db.select(func.coalesce(func.max(Billet.id_billet), 0))) + 1
                db.session.add(Billet(id_billet=prochain_id,id_festival=festival.id_festival,email_user=current_user.email_user))
                db.session.commit()
                flash("Votre billet a été réservé avec succès.", "success")
        return redirect(url_for("client.billets"))

    mes_billets = db.session.execute(db.select(Billet).where(Billet.email_user == current_user.email_user).order_by(Billet.id_billet.desc())).scalars().all()
    festivals = db.session.execute(db.select(Festival).order_by(Festival.date_debut_festival)).scalars().all()
    return render_template("billetsClient.html",title="Mes billets",billets=mes_billets,festivals=festivals,)


@client_bp.route("/client/compte/")
@client_required
def compte():
    return render_template("compteClient.html", title="Mon compte")
