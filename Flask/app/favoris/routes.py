from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from ..app import db
from ..models import Enregistrer_favoris, Groupe
from ..recommandation import invalider_cache_recommandations
from . import favoris_bp

@favoris_bp.route('/groupe/<int:id_groupe>/')
def details_groupe(id_groupe):
    groupe = db.session.get(Groupe, id_groupe)
    if groupe is None:
        abort(404)
    return render_template(
        "details_groupe.html",
        title=groupe.nom_groupe,
        groupe=groupe
    )

@favoris_bp.route('/favoris/')
@login_required
def favoris_client():
    favoris = db.session.execute(db.select(Enregistrer_favoris.id_groupe).where(Enregistrer_favoris.email_user == current_user.email_user)).scalars().all()
    groupesFav = db.session.execute(db.select(Groupe).where(Groupe.id_groupe.in_(favoris))).scalars().all()

    return render_template(
        "favoris.html",
        title="Mes Favoris",
        groupesFav=groupesFav
    )

@favoris_bp.route('/favoris/supprimer/<int:id_groupe>', methods=['POST'])
@login_required
def supprimer_favori(id_groupe):
    favori = db.session.get(Enregistrer_favoris, (id_groupe, current_user.email_user))
    if favori:
        db.session.delete(favori)
        invalider_cache_recommandations(current_user.email_user)
        db.session.commit()
        flash("Le groupe a été retiré de vos favoris.", "success")
    else:
        flash("Ce groupe n'était pas dans vos favoris.", "warning")
    return redirect(url_for('fav.favoris_client'))