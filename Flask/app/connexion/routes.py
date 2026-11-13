from flask import flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_user, logout_user
from sqlalchemy.exc import SQLAlchemyError

from .. import app
from ..database import connect_database, disconnect_database
from ..models import DatabaseUser
from . import connexion_bp
from .forms import LoginForm


@connexion_bp.route("/login/", methods=("GET", "POST"))
def login():
    if current_user.is_authenticated:
        return redirect(url_for("consultation.consultation"))

    form = LoginForm()
    if request.method == "GET":
        form.next.data = request.args.get("next", "")

    if form.validate_on_submit():
        username = form.username.data.strip()
        password = form.password.data
        database = form.database.data.strip()
        try:
            connection = connect_database(username, password, database)
        except SQLAlchemyError:
            flash("Connexion impossible : identifiant, mot de passe ou base de données invalide.", "error")
        else:
            app.database_connection = connection
            session["database_credentials"] = (username, password, database)
            login_user(DatabaseUser(username, database))
            return redirect(url_for("consultation.consultation"))

    return render_template("connexion.html",
                           title="Connexion",
                           form=form)


@connexion_bp.route("/logout/")
def logout():
    disconnect_database(app.database_connection)
    app.database_connection = None
    session.pop("database_credentials", None)
    logout_user()
    return redirect(url_for("connexion.login"))