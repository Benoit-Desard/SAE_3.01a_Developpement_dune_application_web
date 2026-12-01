from flask import abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from ..app import db
from ..models import Enregistrer_favoris, Groupe
from ..recommandation import invalider_cache_recommandations
from . import accueil_bp

@accueil_bp.route('/')
@accueil_bp.route('/accueil/')
def accueil():
    return render_template("accueil.html",title="Accueil")

@accueil_bp.route('/menu/')
def menu():
    return render_template("accueil.html", title="Menu")

@accueil_bp.route('/Accueilartistes/')
def Accueilartistes():
    groupes = db.session.execute(
        db.select(Groupe)
    ).scalars().all()
    if current_user.is_authenticated:
        favoris = db.session.execute(
        db.select(Enregistrer_favoris.id_groupe).where(
            Enregistrer_favoris.email_user == current_user.email_user
        )).scalars().all()
    else:
        favoris = []

    return render_template(
        "Accueilartistes.html",
        title="Nos Artistes du moment",
        groupes=groupes,
        favoris=favoris
    )


@accueil_bp.route('/groupes/<int:id_groupe>/')
def detail_groupe(id_groupe):
    groupe = db.session.get(Groupe, id_groupe)
    if groupe is None:
        abort(404)

    return render_template(
        "detailGroupe.html",
        title=groupe.nom_groupe,
        groupe=groupe,
    )


@accueil_bp.route('/groupe/<int:id_groupe>/favoris/', methods=['POST'])
@login_required
def selection_favori(id_groupe):
    favoris = db.session.get(Enregistrer_favoris, (id_groupe, current_user.email_user))

    if favoris is None :
        db.session.add(Enregistrer_favoris(id_groupe=id_groupe, email_user=current_user.email_user))
    else:
        db.session.delete(favoris)

    invalider_cache_recommandations(current_user.email_user)
    db.session.commit()
    return redirect(request.referrer or url_for('accueil.Accueilartistes'))