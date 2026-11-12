from flask import current_app, flash, redirect, render_template, request, url_for
from .. import app
from . import organisateur_bp

@organisateur_bp.route('/organisateur/')
def organisateur():
    return render_template("organisateur.html",
                           title="Organisateur",)

@organisateur_bp.route('/organisateur/billets/')
def organisateur_billets():
    return render_template("billets.html",
                           title="Organisateur",)