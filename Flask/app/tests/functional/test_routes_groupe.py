import pytest

from app import db
from app.models import Gerer, Groupe, Utilisateur


@pytest.fixture
def group_user(client):
    email = "functional-group@example.com"
    with client.application.app_context():
        db.session.add(Utilisateur(email, "test-password", 3))
        db.session.commit()

    with client.session_transaction() as session:
        session["_user_id"] = email
        session["_fresh"] = True

    yield email

    with client.application.app_context():
        db.session.execute(db.delete(Gerer).where(Gerer.email_user == email))
        user = db.session.get(Utilisateur, email)
        if user:
            db.session.delete(user)
        db.session.commit()


@pytest.mark.parametrize(
    "path",
    ["/groupe/", "/hebergements/", "/artistes/", "/evenements/"],
)
def test_group_routes_require_authentication(client, path):
    response = client.get(path)

    assert response.status_code == 302
    assert "/connexion/" in response.headers["Location"]


@pytest.mark.parametrize(
    "path",
    ["/groupe/", "/hebergements/", "/artistes/", "/evenements/"],
)
def test_group_pages_render_without_managed_groups(client, group_user, path):
    assert client.get(path).status_code == 200


def test_group_pages_render_data_for_a_managed_group(client, group_user):
    with client.application.app_context():
        groupe = db.session.execute(db.select(Groupe)).scalars().first()
        assert groupe is not None
        group_id = groupe.id_groupe
        db.session.add(Gerer(group_id, group_user))
        db.session.commit()

    with client.application.app_context():
        managed_groups = db.session.execute(
            db.select(Gerer.id_groupe).where(Gerer.email_user == group_user)
        ).scalars().all()
        assert managed_groups == [group_id]

    for path in ("/groupe/", "/hebergements/", "/artistes/", "/evenements/"):
        assert client.get(path).status_code == 200
