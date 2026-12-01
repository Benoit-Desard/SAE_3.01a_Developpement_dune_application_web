from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func
from ..app import db
from ..models import Billet, Enregistrer_favoris, Festival, Groupe, Participer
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

@billeterie_bp.route('/billeterie/<int:festival_id>/achat', methods=['POST'])
def achatEnCours(festival_id):
    festival = db.session.execute(db.select(Festival).filter_by(id_festival=festival_id)).scalar_one_or_none()
    if festival is None:
        return redirect(url_for('billeterie.billeterie'))

    nbBillets = request.form.get('nbBillets', type=int)
    if nbBillets is None or nbBillets <= 0:
        flash('Le nombre de billets doit être supérieur à 0', 'erreur')
        return redirect(url_for('billeterie.achat', festival_id=festival_id))

    if nbBillets > festival.nb_billet_max:
        flash(f'Il n\'y a pas assez de billets disponibles. Il reste {festival.nb_billet_max} billets.', 'erreur')
        return redirect(url_for('billeterie.achat', festival_id=festival_id))

    festival.nb_billet_max -= nbBillets
    for i in range(nbBillets):
        db.session.add(Billet(None, festival_id, current_user.email_user))

    db.session.commit()

    flash(f'Achat de {nbBillets} billet(s) pour le festival "{festival.nom_festival}" réussi', 'validé')
    return redirect(url_for('billeterie.achat', festival_id=festival_id))

@billeterie_bp.route('/billeterie/mesbillets')
@login_required
def mesBillets():
    billets = db.session.execute(
        db.select(Festival, func.count(Billet.id_billet).label('nb_billets'))
        .join(Billet, Billet.id_festival == Festival.id_festival)
        .where(Billet.email_user == current_user.email_user)
        .group_by(Festival.id_festival)
        .order_by(Festival.date_debut_festival)
    ).all()
    return render_template('mesBillets.html', title='Mes Billets', billets=billets)

@billeterie_bp.route('/billeterie/mesbillets/<int:festival_id>/supprimer', methods=['POST'])
@login_required
def supprimerBillet(festival_id):
    billets = db.session.execute(
        db.select(Billet)
        .filter_by(id_festival=festival_id, email_user=current_user.email_user)
    ).scalars().all()

    festival = db.session.execute(db.select(Festival).filter_by(id_festival=festival_id)).scalar_one_or_none()

    festival.nb_billet_max += request.form.get('nbBilletsASupr', type=int)
    count = 0
    for billet in billets:
        db.session.delete(billet)
        count += 1
        if count >= request.form.get('nbBilletsASupr', type=int):
            break
    db.session.commit()
    return redirect(url_for('billeterie.mesBillets'))