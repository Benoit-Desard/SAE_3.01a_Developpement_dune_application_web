from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from ..app import db
from ..models import Enregistrer_favoris, Festival, Groupe, Participer
from . import billeterie_bp

@billeterie_bp.route('/billeterie/')
def billeterie():
    lesFestivals = db.session.execute(db.select(Festival)).scalars().all()
    return render_template('billeterie.html', title='Billeterie', lesFestivals = lesFestivals)

@billeterie_bp.route('/billeterie/<int:festival_id>')
def achat(festival_id):
    festival = db.session.execute(db.select(Festival).filter_by(id_festival=festival_id)).scalar_one_or_none()
    groupes = db.session.execute(db.select(Groupe).join(Participer, Participer.id_groupe == Groupe.id_groupe).filter(Participer.id_festival == festival_id)).scalars().all()

    if festival is None:
        return redirect(url_for('billeterie.billeterie'))

    return render_template('achatBillet.html', title='Achat', festival=festival, groupes=groupes)