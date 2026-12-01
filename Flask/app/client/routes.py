from functools import wraps

from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from ..app import db
from ..models import Billet, Evenement, Festival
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
    festivals = db.session.execute(
        db.select(Festival).order_by(Festival.date_debut_festival)
    ).scalars().all()
    evenements = db.session.execute(
        db.select(Evenement)
        .where(Evenement.est_public.is_(True))
        .order_by(Evenement.date_debut_evenement)
    ).scalars().all()
    return render_template(
        "accueilClient.html",
        title="Espace client",
        festivals=festivals,
        evenements=evenements[:3],
    )


@client_bp.route("/client/evenements/")
@client_required
def evenements():
    liste_evenements = db.session.execute(
        db.select(Evenement)
        .where(Evenement.est_public.is_(True))
        .order_by(Evenement.date_debut_evenement)
    ).scalars().all()
    return render_template(
        "evenementsClient.html",
        title="Les événements",
        evenements=liste_evenements,
    )


@client_bp.route("/client/billets/", methods=("GET", "POST"))
@client_required
def billets():
    if request.method == "POST":
        id_festival = request.form.get("id_festival", type=int)
        festival = db.session.get(Festival, id_festival)
        if festival is None:
            flash("Le festival demandé est introuvable.", "error")
        else:
            billets_vendus = db.session.scalar(
                db.select(func.count(Billet.id_billet)).where(
                    Billet.id_festival == festival.id_festival
                )
            )
            billet_deja_achete = db.session.scalar(
                db.select(func.count(Billet.id_billet)).where(
                    Billet.id_festival == festival.id_festival,
                    Billet.email_user == current_user.email_user,
                )
            )
            if billet_deja_achete:
                flash("Vous possédez déjà un billet pour ce festival.", "warning")
            elif billets_vendus >= festival.nb_billet_max:
                flash("Ce festival n'a plus de billets disponibles.", "error")
            else:
                prochain_id = db.session.scalar(
                    db.select(func.coalesce(func.max(Billet.id_billet), 0))
                ) + 1
                db.session.add(
                    Billet(
                        id_billet=prochain_id,
                        id_festival=festival.id_festival,
                        email_user=current_user.email_user,
                    )
                )
                db.session.commit()
                flash("Votre billet a été réservé avec succès.", "success")
        return redirect(url_for("client.billets"))

    mes_billets = db.session.execute(
        db.select(Billet)
        .where(Billet.email_user == current_user.email_user)
        .order_by(Billet.id_billet.desc())
    ).scalars().all()
    festivals = db.session.execute(
        db.select(Festival).order_by(Festival.date_debut_festival)
    ).scalars().all()
    return render_template(
        "billetsClient.html",
        title="Mes billets",
        billets=mes_billets,
        festivals=festivals,
    )


@client_bp.route("/client/compte/")
@client_required
def compte():
    return render_template("compteClient.html", title="Mon compte")
