from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func
from ..app import db
from ..models import Billet, Enregistrer_favoris, Festival, Groupe, Participer
from ..recommandation import invalider_cache_recommandations
from . import billeterie_bp

MAX_BILLETS_PAR_UTILISATEUR = 20

@billeterie_bp.route('/billeterie/')
def billeterie():
    lesFestivals = db.session.execute(db.select(Festival)).scalars().all()
    return render_template('billeterie.html', title='Billeterie', lesFestivals = lesFestivals)

@billeterie_bp.route('/billeterie/<int:festival_id>')
def achat(festival_id):
    festival = db.session.execute(db.select(Festival).filter_by(id_festival=festival_id)).scalar_one_or_none()
    if festival is None:
        return redirect(url_for('billeterie.billeterie'))

    groupes = db.session.execute(db.select(Groupe).join(Participer, Participer.id_groupe == Groupe.id_groupe).filter(Participer.id_festival == festival_id)).scalars().all()
    stockDisponible = max(0, festival.nb_billet_max or 0)
    if current_user.is_authenticated:
        billetsPossedes = db.session.execute(
            db.select(func.count(Billet.id_billet)).where(
                Billet.id_festival == festival_id,
                Billet.email_user == current_user.email_user,
            )
        ).scalar_one()
        billetsRestants = max(0, MAX_BILLETS_PAR_UTILISATEUR - billetsPossedes)
        maxAchat = min(billetsRestants, stockDisponible)
    else:
        billetsPossedes = None
        billetsRestants = 0
        maxAchat = 0

    return render_template(
        'achatBillet.html',
        title='Achat',
        festival=festival,
        groupes=groupes,
        stock_disponible=stockDisponible,
        max_achat=maxAchat,
        max_billets=MAX_BILLETS_PAR_UTILISATEUR,
        billets_possedes=billetsPossedes,
    )

@billeterie_bp.route('/billeterie/<int:festival_id>/achat', methods=['POST'])
@login_required
def achatEnCours(festival_id):
    festival = db.session.execute(
        db.select(Festival).filter_by(id_festival=festival_id).with_for_update()
    ).scalar_one_or_none()
    if festival is None:
        return redirect(url_for('billeterie.billeterie'))

    nbBillets = request.form.get('nbBillets', type=int)
    if nbBillets is None or nbBillets <= 0:
        flash('Le nombre de billets doit être supérieur à 0', 'erreur')
        return redirect(url_for('billeterie.achat', festival_id=festival_id))

    billetsPossedes = db.session.execute(
        db.select(func.count(Billet.id_billet)).where(
            Billet.id_festival == festival_id,
            Billet.email_user == current_user.email_user,
        )
    ).scalar_one()
    billetsRestants = max(0, MAX_BILLETS_PAR_UTILISATEUR - billetsPossedes)
    if nbBillets > billetsRestants:
        flash(
            f'Vous pouvez détenir au maximum {MAX_BILLETS_PAR_UTILISATEUR} billets pour ce festival. '
            f'Vous en avez déjà {billetsPossedes} ; vous pouvez en acheter {billetsRestants} au maximum.',
            'erreur',
        )
        return redirect(url_for('billeterie.achat', festival_id=festival_id))

    stockDisponible = max(0, festival.nb_billet_max or 0)
    if nbBillets > stockDisponible:
        flash(f'Il n\'y a pas assez de billets disponibles. Il reste {stockDisponible} billets.', 'erreur')
        return redirect(url_for('billeterie.achat', festival_id=festival_id))

    try:
        festival.nb_billet_max -= nbBillets
        for _ in range(nbBillets):
            db.session.add(Billet(None, festival_id, current_user.email_user))
        invalider_cache_recommandations(current_user.email_user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash('Erreur lors de l\'enregistrement de l\'achat.', 'erreur')
        return redirect(url_for('billeterie.achat', festival_id=festival_id))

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
    festival = db.session.execute(
        db.select(Festival).filter_by(id_festival=festival_id).with_for_update()
    ).scalar_one_or_none()
    if festival is None:
        flash('Festival introuvable.', 'erreur')
        return redirect(url_for('billeterie.mesBillets'))

    billets = db.session.execute(
        db.select(Billet)
        .filter_by(id_festival=festival_id, email_user=current_user.email_user)
    ).scalars().all()
    nbBilletsASupprimer = request.form.get('nbBilletsASupr', type=int)

    if nbBilletsASupprimer is None or nbBilletsASupprimer <= 0:
        flash('La quantité à supprimer doit être supérieure à 0.', 'erreur')
        return redirect(url_for('billeterie.mesBillets'))
    if nbBilletsASupprimer > len(billets):
        flash('Vous ne possédez pas autant de billets pour ce festival.', 'erreur')
        return redirect(url_for('billeterie.mesBillets'))
    if festival.nb_billet_max is None:
        flash('Le stock de billets de ce festival n\'est pas renseigné ; suppression impossible.', 'erreur')
        return redirect(url_for('billeterie.mesBillets'))

    try:
        for billet in billets[:nbBilletsASupprimer]:
            db.session.delete(billet)
        festival.nb_billet_max += nbBilletsASupprimer
        invalider_cache_recommandations(current_user.email_user)
        db.session.commit()
        flash(f'{nbBilletsASupprimer} billet(s) supprimé(s).', 'success')
    except Exception:
        db.session.rollback()
        flash('Erreur lors de la suppression des billets.', 'erreur')
    return redirect(url_for('billeterie.mesBillets'))
