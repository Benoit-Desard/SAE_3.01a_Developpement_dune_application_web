from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from ..app import db
from ..models import Enregistrer_favoris, Groupe
from . import favoris_bp

@favoris_bp.route('/favoris/')
@login_required
def favoris():
    favoris = db.session.execute(db.select(Enregistrer_favoris.id_groupe).where(Enregistrer_favoris.email_user == current_user.email_user)).scalars().all()

    groupesFav = db.session.execute(
        db.select(Groupe).where(Groupe.id_groupe.in_(favoris))
    ).scalars().all()

    return render_template(
        "favoris.html",
        title="Mes Favoris",
        groupesFav=groupesFav
    )