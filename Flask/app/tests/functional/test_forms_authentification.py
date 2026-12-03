from hashlib import sha256

from app.authentification.forms import (
    ChangePasswordForm,
    LoginForm,
    RegistrationForm,
)
from app.models import Utilisateur


def test_login_form_requires_credentials(testapp):
    with testapp.test_request_context("/connexion/", method="POST"):
        form = LoginForm()
        assert not form.validate()
        assert form.email_user.errors
        assert form.mdp_user.errors


def test_registration_form_checks_password_confirmation(testapp):
    with testapp.test_request_context("/inscription/", method="POST"):
        form = RegistrationForm(
            data={
                "email_user": "new@example.com",
                "mdp_user": "secret",
                "mdp_confirmation": "different",
            }
        )
        assert not form.validate()
        assert "Les mots de passe doivent être identiques." in form.mdp_confirmation.errors


def test_change_password_form_accepts_matching_passwords(testapp):
    with testapp.test_request_context("/mot-de-passe/", method="POST"):
        form = ChangePasswordForm(
            data={
                "email_user": "user@example.com",
                "current_mdp_user": "old",
                "new_mdp_user": "new",
                "new_mdp_confirmation": "new",
            }
        )
        assert form.validate()


def test_login_form_authenticates_matching_password(testapp, monkeypatch):
    user = Utilisateur(
        "user@example.com",
        sha256("secret".encode()).hexdigest(),
        4,
    )
    monkeypatch.setattr("app.authentification.forms.load_user", lambda email: user)

    with testapp.test_request_context("/connexion/"):
        form = LoginForm(data={"email_user": user.email_user, "mdp_user": "secret"})
        assert form.get_authenticated_user() is user


def test_login_form_rejects_unknown_user(testapp, monkeypatch):
    monkeypatch.setattr("app.authentification.forms.load_user", lambda email: None)

    with testapp.test_request_context("/connexion/"):
        form = LoginForm(data={"email_user": "unknown@example.com", "mdp_user": "secret"})
        assert form.get_authenticated_user() is None
