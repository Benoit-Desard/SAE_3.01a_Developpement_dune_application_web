from flask import current_app, flash, redirect, render_template, request, url_for
from .. import app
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
    return render_template("Accueilartistes.html",title="Nos Artistes du moment")