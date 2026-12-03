from hashlib import sha256

import pytest
from app import db
from app.authentification.forms import LoginForm
from app.models import Utilisateur, load_user


@pytest.mark.parametrize("path", ["/mot-de-passe/", "/deconnexion/"])
def test_authentication_protected_routes_redirect_anonymous_users(client, path):
    response = client.get(path)
    assert response.status_code == 302
    assert "/connexion/" in response.headers["Location"]


def test_invalid_login_is_rejected(client, monkeypatch):
    monkeypatch.setattr(LoginForm, "get_authenticated_user", lambda form: None)

    response = client.post(
        "/connexion/",
        data={"email_user": "user@example.com", "mdp_user": "wrong"},
    )

    assert response.status_code == 200
    assert "incorrect" in response.get_data(as_text=True)


def test_valid_login_redirects_to_client_area(client, monkeypatch):
    user = Utilisateur("user@example.com", "hash", 4)
    monkeypatch.setattr(LoginForm, "get_authenticated_user", lambda form: user)

    response = client.post(
        "/connexion/",
        data={"email_user": user.email_user, "mdp_user": "secret"},
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/client/")


def test_registration_rejects_existing_email(client, monkeypatch):
    monkeypatch.setattr(
        "app.authentification.routes.load_user",
        lambda email: Utilisateur(email, "hash", 4),
    )

    response = client.post(
        "/inscription/",
        data={
            "email_user": "existing@example.com",
            "mdp_user": "secret",
            "mdp_confirmation": "secret",
        },
    )

    assert response.status_code == 200
    assert "déjà utilisé" in response.get_data(as_text=True)


def test_change_password_rejects_wrong_current_password(client):
    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    response = client.post(
        "/mot-de-passe/",
        data={
            "email_user": "user",
            "current_mdp_user": "wrong",
            "new_mdp_user": "new",
            "new_mdp_confirmation": "new",
        },
    )

    assert response.status_code == 200
    assert "incorrect" in response.get_data(as_text=True)


def test_logout_redirects_authenticated_user(client):
    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    response = client.get("/deconnexion/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/accueil/")


@pytest.mark.parametrize(
    ("role", "expected"),
    [(1, "/accueil/"), (2, "/organisateur/accueil/")],
)
def test_login_redirects_by_role(client, monkeypatch, role, expected):
    user = Utilisateur(f"role{role}@example.com", "hash", role)
    monkeypatch.setattr(LoginForm, "get_authenticated_user", lambda form: user)

    response = client.post(
        "/connexion/",
        data={"email_user": user.email_user, "mdp_user": "secret"},
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith(expected)


def test_registration_creates_and_authenticates_new_user(client):
    email = "temporary-test-user@example.com"

    response = client.post(
        "/inscription/",
        data={
            "email_user": email,
            "mdp_user": "secret",
            "mdp_confirmation": "secret",
        },
    )

    try:
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/client/")
    finally:
        with client.application.app_context():
            user = load_user(email)
            if user is not None:
                db.session.delete(user)
                db.session.commit()


def test_change_password_updates_then_restores_password(client):
    with client.application.app_context():
        user = load_user("user")
        old_password = user.mdp_user
        user.mdp_user = sha256("mdp1234".encode()).hexdigest()
        db.session.commit()

    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    try:
        response = client.post(
            "/mot-de-passe/",
            data={
                "email_user": "user",
                "current_mdp_user": "mdp1234",
                "new_mdp_user": "new-secret",
                "new_mdp_confirmation": "new-secret",
            },
        )
        assert response.status_code == 302
    finally:
        with client.application.app_context():
            user.mdp_user = old_password
            db.session.commit()
