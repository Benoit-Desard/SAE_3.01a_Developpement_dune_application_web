import pytest
from app import db
from app.models import Billet, Festival


@pytest.mark.parametrize("path", ["/billeterie/", "/billeterie/999999"])
def test_ticket_public_routes_are_accessible(client, path):
    response = client.get(path)
    assert response.status_code in {200, 302}


def test_existing_festival_purchase_page_is_accessible(client):
    assert client.get("/billeterie/1").status_code == 200


def test_ticket_purchase_succeeds_for_valid_quantity(client):
    with client.application.app_context():
        festival = db.session.get(Festival, 1)
        original_max = festival.nb_billet_max
        existing_ids = {
            billet.id_billet
            for billet in db.session.execute(
                db.select(Billet).where(Billet.id_festival == 1, Billet.email_user == "user")
            ).scalars()
        }

    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    try:
        response = client.post("/billeterie/1/achat", data={"nbBillets": 1})
        assert response.status_code == 302
    finally:
        with client.application.app_context():
            festival = db.session.get(Festival, 1)
            festival.nb_billet_max = original_max
            for billet in db.session.execute(
                db.select(Billet).where(Billet.id_festival == 1, Billet.email_user == "user")
            ).scalars():
                if billet.id_billet not in existing_ids:
                    db.session.delete(billet)
            db.session.commit()


def test_authenticated_user_can_remove_a_ticket(client):
    with client.application.app_context():
        billet = db.session.execute(
            db.select(Billet)
            .where(
                Billet.id_festival == 1,
                Billet.email_user == "raphael.lebihan37@gmail.com",
            )
            .order_by(Billet.id_billet)
        ).scalars().first()
        festival = db.session.get(Festival, 1)
        original_max = festival.nb_billet_max
        billet_data = (billet.id_billet, billet.id_festival, billet.email_user)

    with client.session_transaction() as session:
        session["_user_id"] = "raphael.lebihan37@gmail.com"
        session["_fresh"] = True

    try:
        response = client.post(
            "/billeterie/mesbillets/1/supprimer",
            data={"nbBilletsASupr": 1},
        )
        assert response.status_code == 302
    finally:
        with client.application.app_context():
            festival = db.session.get(Festival, 1)
            festival.nb_billet_max = original_max
            if db.session.get(Billet, billet_data[0]) is None:
                db.session.add(Billet(*billet_data))
            db.session.commit()


def test_ticket_list_redirects_anonymous_users(client):
    response = client.get("/billeterie/mesbillets")
    assert response.status_code == 302
    assert "/connexion/" in response.headers["Location"]


def test_purchase_of_unknown_festival_redirects(client):
    response = client.post("/billeterie/999999/achat", data={"nbBillets": 1})
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/billeterie/")


@pytest.mark.parametrize("quantity", [0, -1, 10000])
def test_purchase_rejects_invalid_or_unavailable_quantity(client, quantity):
    response = client.post("/billeterie/1/achat", data={"nbBillets": quantity})

    assert response.status_code == 302
    assert "/billeterie/1" in response.headers["Location"]


def test_ticket_list_is_accessible_to_authenticated_user(client):
    with client.session_transaction() as session:
        session["_user_id"] = "user"
        session["_fresh"] = True

    assert client.get("/billeterie/mesbillets").status_code == 200
