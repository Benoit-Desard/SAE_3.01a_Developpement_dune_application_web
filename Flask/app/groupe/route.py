from flask import render_template
from flask_login import current_user, login_required

from ..app import db
from ..models import (
    Affectation_Hebergement,
    Appartenir,
    Evenement,
    Gerer,
    Groupe,
    Membre,
    Se_produire,
)
from . import groupe_bp


def get_groupe():
    """Renvoie les groupes gérés par l'utilisateur connecté."""
    return db.session.execute(
        db.select(Groupe)
        .join(Gerer, Gerer.id_groupe == Groupe.id_groupe)
        .where(Gerer.email_user == current_user.email_user)
    ).scalars().all()


def get_affectations_hebergement(groupes):
    """Renvoie les affectations journalières des groupes fournis."""
    id_groupes = [groupe.id_groupe for groupe in groupes]
    if not id_groupes:
        return []

    return db.session.execute(
        db.select(Affectation_Hebergement)
        .where(Affectation_Hebergement.id_groupe.in_(id_groupes))
        .order_by(Affectation_Hebergement.date_hebergement)
    ).scalars().all()


def get_artistes(groupes):
    """Renvoie les membres des groupes fournis."""
    id_groupes = [groupe.id_groupe for groupe in groupes]
    if not id_groupes:
        return []

    return db.session.execute(
        db.select(Membre)
        .join(Appartenir, Appartenir.id_membre == Membre.id_membre)
        .where(Appartenir.id_groupe.in_(id_groupes))
        .distinct()
    ).scalars().all()


def get_evenements(groupes):
    """Renvoie les événements où les groupes fournis se produisent."""
    id_groupes = [groupe.id_groupe for groupe in groupes]
    if not id_groupes:
        return []

    return db.session.execute(
        db.select(Evenement)
        .join(Se_produire, Se_produire.id_evenement == Evenement.id_evenement)
        .where(Se_produire.id_groupe.in_(id_groupes))
        .distinct()
    ).scalars().all()


@groupe_bp.route("/groupe/")
@login_required
def accueil():
    return render_template("accueilGroupe.html", groupes=get_groupe())


@groupe_bp.route("/hebergements/")
@login_required
def groupe_hebergement():
    groupes = get_groupe()
    return render_template(
        "hebergement.html",
        title="Mes hébergements",
        affectations=get_affectations_hebergement(groupes),
    )


@groupe_bp.route("/artistes/")
@login_required
def groupe_artistes():
    groupes = get_groupe()
    return render_template(
        "artistes.html",
        title="Les membres de mon groupe",
        membres=get_artistes(groupes),
    )


@groupe_bp.route("/evenements/")
@login_required
def groupe_evenements():
    groupes = get_groupe()
    return render_template(
        "evenement.html",
        title="Mes événements",
        evenements=get_evenements(groupes),
    )
