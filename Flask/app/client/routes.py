from functools import wraps
from datetime import date, datetime, timedelta

from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from ..app import db
from ..models import *
from ..recommandation import calculer_score_groupe, invalider_cache_recommandations
from . import client_bp


def client_required(view):
    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):
        if current_user.id_role != 4:
            abort(403)
        return view(*args, **kwargs)

    return wrapped_view



@client_bp.route("/suggestions/")
@client_required
def accueil():
    festivals = db.session.execute(db.select(Festival).order_by(Festival.date_debut_festival)).scalars().all()
    evenements_recommandes = _recommander_evenements(current_user.email_user, festivals)
    return render_template("suggestions.html",title="Suggestions",festivals=festivals,evenements_recommandes=evenements_recommandes)


def _evenement_preinscriptible(id_evenement):
    evenement = db.session.execute(
        db.select(Evenement)
        .join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement)
        .where(
            Evenement.id_evenement == id_evenement,
            Evenement.est_public.is_(True),
            Evenement.necessite_preinscription.is_(True),
        )
        .distinct()
    ).scalar_one_or_none()
    if not evenement or not evenement.date_debut_evenement or evenement.date_debut_evenement <= datetime.now():
        return None
    return evenement


@client_bp.route("/preinscriptions/")
@client_required
def preinscriptions():
    evenements = db.session.execute(
        db.select(Evenement)
        .join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement)
        .where(
            Evenement.est_public.is_(True),
            Evenement.necessite_preinscription.is_(True),
            Evenement.date_debut_evenement > datetime.now(),
        )
        .order_by(Evenement.date_debut_evenement)
        .distinct()
    ).scalars().all()
    inscriptions = set(
        db.session.execute(
            db.select(Se_preinscrire.id_evenement).where(
                Se_preinscrire.email_user == current_user.email_user,
                Se_preinscrire.id_evenement.in_(
                    [evenement.id_evenement for evenement in evenements]
                ),
            )
        ).scalars().all()
    ) if evenements else set()
    return render_template(
        "preinscriptions.html",
        title="Pré-inscriptions",
        evenements=evenements,
        inscriptions=inscriptions,
    )


@client_bp.route("/preinscriptions/<int:id_evenement>/inscrire", methods=["POST"])
@client_required
def inscrire_evenement(id_evenement):
    evenement = _evenement_preinscriptible(id_evenement)
    if not evenement:
        flash("Cet événement n'est pas ouvert aux pré-inscriptions.", "danger")
        return redirect(url_for("client.preinscriptions"))

    cle_inscription = (id_evenement, current_user.email_user)
    if db.session.get(Se_preinscrire, cle_inscription):
        flash("Vous êtes déjà pré-inscrit à cet événement.", "warning")
        return redirect(url_for("client.preinscriptions"))

    try:
        db.session.add(Se_preinscrire(id_evenement, current_user.email_user))
        db.session.commit()
        flash("Votre pré-inscription est enregistrée.", "success")
    except IntegrityError:
        db.session.rollback()
        flash("Vous êtes déjà pré-inscrit à cet événement.", "warning")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Impossible d'enregistrer votre pré-inscription.", "danger")
    return redirect(url_for("client.preinscriptions"))


@client_bp.route("/preinscriptions/<int:id_evenement>/annuler", methods=["POST"])
@client_required
def annuler_preinscription(id_evenement):
    evenement = _evenement_preinscriptible(id_evenement)
    if not evenement:
        flash("Cet événement n'est pas ouvert aux pré-inscriptions.", "danger")
        return redirect(url_for("client.preinscriptions"))

    inscription = db.session.get(
        Se_preinscrire, (id_evenement, current_user.email_user)
    )
    if not inscription:
        flash("Vous n'êtes pas pré-inscrit à cet événement.", "warning")
        return redirect(url_for("client.preinscriptions"))

    try:
        db.session.delete(inscription)
        db.session.commit()
        flash("Votre pré-inscription a été annulée.", "success")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Impossible d'annuler votre pré-inscription.", "danger")
    return redirect(url_for("client.preinscriptions"))


@client_bp.route("/preferences/styles/", methods=["GET", "POST"])
@client_required
def preferences_styles():
    styles = db.session.execute(
        db.select(Style_musical).order_by(Style_musical.nom_style)
    ).scalars().all()
    styles_par_id = {style.id_style_musical: style for style in styles}
    preferences = {
        preference.id_style_musical: preference
        for preference in db.session.execute(
            db.select(Preference_Style).where(
                Preference_Style.email_user == current_user.email_user
            )
        ).scalars().all()
    }

    if request.method == "POST":
        selections = {
            style.id_style_musical: request.form.get(
                f"style_{style.id_style_musical}", ""
            )
            for style in styles
        }
        if (
            any(
                f"style_{style.id_style_musical}" not in request.form
                for style in styles
            )
            or any(selection not in ("", "0", "2") for selection in selections.values())
        ):
            flash("Une préférence de style est invalide.", "danger")
            return redirect(url_for("client.preferences_styles"))

        try:
            for style_id, selection in selections.items():
                preference = preferences.get(style_id)
                if selection == "":
                    if preference:
                        db.session.delete(preference)
                elif preference:
                    preference.coefficient = float(selection)
                else:
                    db.session.add(
                        Preference_Style(
                            current_user.email_user,
                            style_id,
                            float(selection),
                        )
                    )

            invalider_cache_recommandations(current_user.email_user)
            db.session.commit()
            flash("Vos préférences musicales ont été enregistrées.", "success")
        except SQLAlchemyError:
            db.session.rollback()
            flash("Impossible d'enregistrer vos préférences musicales.", "danger")
        return redirect(url_for("client.preferences_styles"))

    styles_affiches = []
    for style in styles:
        chemin = []
        styles_visites = set()
        style_actuel = style
        while style_actuel and style_actuel.id_style_musical not in styles_visites:
            styles_visites.add(style_actuel.id_style_musical)
            chemin.append(style_actuel.nom_style or "Style sans nom")
            style_actuel = styles_par_id.get(style_actuel.id_style_parent)
        preference = preferences.get(style.id_style_musical)
        styles_affiches.append(
            {
                "id": style.id_style_musical,
                "label": " / ".join(reversed(chemin)),
                "coefficient": preference.coefficient if preference else None,
            }
        )
    styles_affiches.sort(key=lambda style: style["label"].casefold())
    return render_template(
        "preferencesStyles.html",
        title="Mes styles musicaux",
        styles=styles_affiches,
    )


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
