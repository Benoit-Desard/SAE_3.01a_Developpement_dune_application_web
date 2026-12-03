from app import db
from app.models import Billet, Festival

import pytest


@pytest.mark.parametrize(
    "path",
    ["/client/", "/client/evenements/", "/client/billets/", "/client/compte/"],
)
def test_client_routes_require_authentication(client, path):
    response = client.get(path)
    assert response.status_code == 302
    assert "/connexion/" in response.headers["Location"]


def test_non_client_user_is_forbidden(client):
    with client.session_transaction() as session:
        session["_user_id"] = "organisateur"
        session["_fresh"] = True

    response = client.get("/client/")

    assert response.status_code == 403


@pytest.mark.parametrize(
    "path",
    ["/client/", "/client/evenements/", "/client/billets/", "/client/compte/"],
)
def test_client_routes_are_accessible_to_client_user(client, path):
    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    response = client.get(path)

    assert response.status_code == 200


def test_client_ticket_purchase_rejects_unknown_festival(client):
    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    response = client.post("/client/billets/", data={"id_festival": 999999})

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/client/billets/")


def test_client_purchase_and_duplicate_purchase_are_handled(client):
    with client.application.app_context():
        festival = db.session.get(Festival, 1)
        original_max = festival.nb_billet_max
        existing_ids = {
            billet.id_billet
            for billet in db.session.execute(
                db.select(Billet).where(
                    Billet.id_festival == 1,
                    Billet.email_user == "user",
                )
            ).scalars()
        }

    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    try:
        first = client.post("/client/billets/", data={"id_festival": 1})
        second = client.post("/client/billets/", data={"id_festival": 1})

        assert first.status_code == 302
        assert second.status_code == 302
    finally:
        with client.application.app_context():
            festival = db.session.get(Festival, 1)
            festival.nb_billet_max = original_max
            for billet in db.session.execute(
                db.select(Billet).where(
                    Billet.id_festival == 1,
                    Billet.email_user == "user",
                )
            ).scalars():
                if billet.id_billet not in existing_ids:
                    db.session.delete(billet)
            db.session.commit()


def test_client_purchase_rejects_sold_out_festival(client):
    with client.application.app_context():
        festival = db.session.get(Festival, 1)
        original_max = festival.nb_billet_max
        festival.nb_billet_max = 0
        db.session.commit()

    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    try:
        response = client.post("/client/billets/", data={"id_festival": 1})
        assert response.status_code == 302
    finally:
        with client.application.app_context():
            db.session.get(Festival, 1).nb_billet_max = original_max
            db.session.commit()


