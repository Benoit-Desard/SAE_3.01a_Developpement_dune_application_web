from flask import current_app, flash, redirect, render_template, request, url_for
from ..app import db
from ..models import Groupe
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

    return render_template(
        "Accueilartistes.html",
        title="Nos Artistes du moment",
        groupes=groupes
    )