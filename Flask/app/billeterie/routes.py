from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from ..app import db
from ..models import Enregistrer_favoris, Festival, Groupe
from . import billeterie_bp

@billeterie_bp.route('/billeterie/')
def billeterie():
    lesFestivals = db.session.execute(db.select(Festival)).scalars().all()
    return render_template('billeterie.html', title='Billeterie', lesFestivals = lesFestivals)