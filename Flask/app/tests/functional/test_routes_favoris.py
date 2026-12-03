import pytest

from app import db
from app.models import Cache_Recommandation, Enregistrer_favoris, Utilisateur


@pytest.fixture
def favorite_client(client):
    email = "functional-favorite@example.com"
    with client.application.app_context():
        db.session.add(Utilisateur(email, "test-password", 4))
        db.session.add(
            Cache_Recommandation(
                email_user=email,
                est_valide=True,
                groupes_ids=[],
                evenements_ids=[],
                festivals_ids=[],
            )
        )
        db.session.commit()

    with client.session_transaction() as session:
        session["_user_id"] = email
        session["_fresh"] = True

    yield email

    with client.application.app_context():
        db.session.execute(
            db.delete(Enregistrer_favoris).where(
                Enregistrer_favoris.email_user == email
            )
        )
        db.session.execute(
            db.delete(Cache_Recommandation).where(
                Cache_Recommandation.email_user == email
            )
        )
        user = db.session.get(Utilisateur, email)
        if user:
            db.session.delete(user)
        db.session.commit()


def test_favorites_route_redirects_anonymous_users(client):
    response = client.get("/favoris/")
    assert response.status_code == 302
    assert "/connexion/" in response.headers["Location"]


def test_favorites_route_is_accessible_to_authenticated_user(
    client, favorite_client
):
    assert client.get("/favoris/").status_code == 200


def test_favorite_removal_deletes_entry_and_invalidates_cache(
    client, favorite_client
):
    with client.application.app_context():
        db.session.add(Enregistrer_favoris(1, favorite_client))
        db.session.commit()

    response = client.post("/favoris/supprimer/1")

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(
            Enregistrer_favoris, (1, favorite_client)
        ) is None
        assert (
            db.session.get(Cache_Recommandation, favorite_client).est_valide
            is False
        )


def test_removing_missing_favorite_is_a_noop(client, favorite_client):
    response = client.post("/favoris/supprimer/999999")

    assert response.status_code == 302
