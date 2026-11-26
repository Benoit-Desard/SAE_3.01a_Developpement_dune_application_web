from hashlib import sha256
from hmac import compare_digest

from flask import flash, redirect, render_template, request, url_for
from flask_login import login_required, login_user, logout_user

from ..app import db
from ..models import Utilisateur, load_user
from . import auth_bp
from .forms import ChangePasswordForm, LoginForm, RegistrationForm


@auth_bp.route("/connexion/", methods=("GET", "POST"))
def connexion():
    form = LoginForm()
    if not form.is_submitted():
        form.next.data = request.args.get("next")
    elif form.validate_on_submit():
        user = form.get_authenticated_user()
        if user:
            login_user(user, remember=form.souvenirUser.data)
            url = url_for("accueil.accueil")
            if user.id_role == 1:
                url = url_for("accueil.accueil")
            elif user.id_role == 2:
                url = url_for("organisateur.accueil")
            elif user.id_role == 3:
                url = url_for("groupes.accueil")
            elif user.id_role == 4:
                url = url_for("client.accueil")
            next_url = form.next.data or url
            return redirect(next_url)
        flash("Identifiant ou mot de passe incorrect.", "error")

    return render_template("connexion.html", title="Connexion", form=form)


@auth_bp.route("/deconnexion/")
@login_required
def deconnexion():
    logout_user()
    return redirect(url_for("accueil.accueil"))


@auth_bp.route("/inscription/", methods=("GET", "POST"))
def inscription():
    form = RegistrationForm()
    if form.validate_on_submit():
        email = form.email_user.data
        password = form.mdp_user.data
        if load_user(email) is not None:
            flash("Cet identifiant est déjà utilisé.", "error")
            return render_template("inscription.html", form=form)

        password_hash = sha256(password.encode()).hexdigest()
        user = Utilisateur(email_user=email, mdp_user=password_hash, id_role=4)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return redirect(url_for("client.accueil"))

    return render_template("inscription.html", form=form)


@auth_bp.route("/mot-de-passe/", methods=("GET", "POST"))
@login_required
def change_password():
    form = ChangePasswordForm()

    if form.validate_on_submit():
        user = load_user(form.email_user.data)
        current_password_hash = sha256(
            form.current_mdp_user.data.encode()
        ).hexdigest()

        if user is None or not compare_digest(
            user.mdp_user, current_password_hash
        ):
            flash("L'identifiant ou le mot de passe actuel est incorrect.", "error")
        else:
            user.mdp_user = sha256(form.new_mdp_user.data.encode()).hexdigest()
            db.session.commit()
            logout_user()
            flash("Le mot de passe a été modifié, veuillez vous reconnecter.", "success")
            return redirect(url_for("auth.connexion"))

    return render_template("motdepasse.html", form=form)
