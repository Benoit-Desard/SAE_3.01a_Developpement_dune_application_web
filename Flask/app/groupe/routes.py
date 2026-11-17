from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import login_required, logout_user
from .. import app
from . import groupe_bp

@groupe_bp.route("/hebergementGroupe/")
def hebergementGroupe():
    return redirect(url_for("hebergementGrp.html"))

@groupe_bp.route("/deconnexion/")
@login_required
def deconnexion():
    logout_user()
    return redirect(url_for("accueil.accueil"))
