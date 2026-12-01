from flask import abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from ..app import db
from ..models import Enregistrer_favoris, Groupe, Preference_Groupe
from ..recommandation import recommandations, invalider_cache_recommandations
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
    groupes_rec_ids, _, _ = recommandations(current_user.email_user)
    favoris = db.session.execute(db.select(Enregistrer_favoris.id_groupe).where(Enregistrer_favoris.email_user == current_user.email_user)).scalars().all()
    favoris_ids = set(favoris)
    groupes_recommandes_ids = [gid for gid in groupes_rec_ids if gid not in favoris_ids]
    groupes_map = {g.id_groupe: g for g in db.session.execute(db.select(Groupe).where(Groupe.id_groupe.in_(groupes_recommandes_ids))).scalars().all()}
    groupes_recommandes = [groupes_map[gid] for gid in groupes_recommandes_ids if gid in groupes_map]
    groupesFav = db.session.execute(db.select(Groupe).where(Groupe.id_groupe.in_(favoris))).scalars().all()
    groupes_dislikes = set(db.session.execute(
        db.select(Preference_Groupe.id_groupe).where(
            Preference_Groupe.email_user == current_user.email_user,
            Preference_Groupe.note == -1
        )
    ).scalars().all())

    return render_template(
        "favoris.html",
        title="Mes Favoris et Recommandations",
        groupesFav=groupesFav,
        groupes_recommandes=groupes_recommandes,
        groupes_dislikes=groupes_dislikes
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

@favoris_bp.route('/favoris/dislike/<int:id_groupe>', methods=['POST'])
@login_required
def dislike_groupe(id_groupe):
    preference = db.session.get(
        Preference_Groupe, (id_groupe, current_user.email_user)
    )
    if preference and preference.note == -1:
        db.session.delete(preference)
        flash("Votre dislike a été annulé.", "success")
    elif preference:
        preference.note = -1
        flash("Ce groupe sera moins recommandé.", "success")
    else:
        db.session.add(Preference_Groupe(
            id_groupe=id_groupe,
            email_user=current_user.email_user,
            note=-1
        ))
        flash("Ce groupe sera moins recommandé.", "success")

    invalider_cache_recommandations(current_user.email_user)
    db.session.commit()
    return redirect(url_for('fav.favoris_client'))