import pytest
from datetime import date, datetime, time
from flask import session
from app import db
from app.models import (
    Hebergement,
    Groupe,
    Organiser,
    Participer,
    Se_derouler,
    Utilisateur,
    habiter,
)

from app.models import Billet, Evenement, Festival, Se_produire
from app.organisateur.routes import (
    dureeEnMinutes,
    festivalLePlusRecent,
    getFestivalsOrganisateur,
    getFestivalActuel,
    parserDateTps,
    parserTemps,
    plageTotaleEvenement,
)


@pytest.mark.parametrize(
    "path",
    [
        "/organisateur/",
        "/organisateur/hebergements/",
        "/organisateur/evenements/",
        "/organisateur/groupes/",
        "/organisateur/planning/",
        "/organisateur/compte/",
    ],
)
def test_organizer_pages_are_registered(client, path):
    response = client.get(path)
    assert response.status_code in {200, 302}


@pytest.mark.parametrize(
    "path",
    [
        "/organisateur/",
        "/organisateur/hebergements/",
        "/organisateur/billets/",
        "/organisateur/evenements/",
        "/organisateur/groupes/",
        "/organisateur/planning/",
        "/organisateur/compte/",
        "/organisateur/hebergements/attribution/",
        "/organisateur/evenements/attribution/",
    ],
)
def test_organizer_pages_are_accessible_to_organizer(client, path):
    with client.session_transaction() as session:
        session["_user_id"] = "organisateur"
        session["_fresh"] = True

    assert client.get(path).status_code == 200


@pytest.mark.parametrize(
    "path",
    ["/organisateur/compte/email/", "/organisateur/compte/mdp/"],
)
def test_organizer_account_pages_are_accessible(client, path):
    with client.session_transaction() as session:
        session["_user_id"] = "organisateur"
        session["_fresh"] = True

    assert client.get(path).status_code == 200


def test_organizer_email_change_rejects_empty_value(client):
    with client.session_transaction() as session:
        session["_user_id"] = "organisateur"
        session["_fresh"] = True

    response = client.post("/organisateur/compte/email/", data={"email_user": ""})

    assert response.status_code == 200


def test_organizer_email_change_rolls_back_when_commit_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/compte/email/",
        data={"email_user": "failed-organizer-email@example.com"},
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Utilisateur, "organisateur") is not None
        assert (
            db.session.get(Utilisateur, "failed-organizer-email@example.com")
            is None
        )


@pytest.mark.parametrize(
    "path",
    ["/organisateur/compte/email/", "/organisateur/compte/mdp/"],
)
def test_organizer_account_changes_redirect_without_authenticated_user(client, path):
    assert client.post(path, data={}).status_code == 302


def test_organizer_can_change_email(client):
    original_email = "temporary-organizer-account@example.com"
    updated_email = "updated-organizer-account@example.com"
    with client.application.app_context():
        db.session.add(
            Utilisateur(
                email_user=original_email,
                mdp_user="temporary-password",
                id_role=2,
            )
        )
        db.session.commit()

    try:
        with client.session_transaction() as session:
            session["_user_id"] = original_email
            session["_fresh"] = True

        response = client.post(
            "/organisateur/compte/email/",
            data={"email_user": updated_email},
        )
        assert response.status_code == 302

        with client.application.app_context():
            assert db.session.get(Utilisateur, updated_email) is not None
            assert db.session.get(Utilisateur, original_email) is None
    finally:
        with client.application.app_context():
            for email in (original_email, updated_email):
                utilisateur = db.session.get(Utilisateur, email)
                if utilisateur is not None:
                    db.session.delete(utilisateur)
            db.session.commit()


def test_organizer_password_change_rejects_empty_value(client):
    with client.session_transaction() as session:
        session["_user_id"] = "organisateur"
        session["_fresh"] = True

    response = client.post("/organisateur/compte/mdp/", data={"mdp_user": ""})

    assert response.status_code == 200


def test_organizer_password_change_rolls_back_when_commit_fails(
    client, monkeypatch
):
    with client.application.app_context():
        original_password = db.session.get(
            Utilisateur, "organisateur"
        ).mdp_user

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/compte/mdp/",
        data={"mdp_user": "failed-temporary-password"},
    )

    assert response.status_code == 200
    with client.application.app_context():
        assert (
            db.session.get(Utilisateur, "organisateur").mdp_user
            == original_password
        )


def test_organizer_account_remains_when_delete_commit_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/compte/supprimer/"
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Utilisateur, "organisateur") is not None


def test_organizer_email_change_rejects_existing_email(client):
    _organizer_client(client)

    response = client.post(
        "/organisateur/compte/email/",
        data={"email_user": "user"},
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    "path",
    [
        "/organisateur/hebergements/ajouter/",
        "/organisateur/evenements/ajouter/",
        "/organisateur/groupes/modifier/1/",
        "/organisateur/evenements/modifier/1/",
        "/organisateur/hebergements/modifier/1/",
    ],
)
def test_organizer_forms_reject_empty_data(client, path):
    assert _organizer_client(client).post(path, data={}).status_code == 200


def _organizer_client(client):
    with client.session_transaction() as session:
        session["_user_id"] = "organisateur"
        session["_fresh"] = True
        session["festival_actif_id"] = 1
    return client


def test_organizer_actions_without_assigned_festival_are_blocked(client):
    email = "organizer-without-festival@example.com"
    with client.application.app_context():
        db.session.add(
            Utilisateur(
                email_user=email,
                mdp_user="temporary-password",
                id_role=2,
            )
        )
        db.session.commit()

    try:
        with client.session_transaction() as session:
            session["_user_id"] = email
            session["_fresh"] = True

        actions = [
            (
                "post",
                "/organisateur/",
                {"data": {"id_festival": 1}},
                302,
            ),
            ("get", "/organisateur/hebergements/modifier/1/", {}, 302),
            ("post", "/organisateur/hebergements/supprimer/1/", {}, 302),
            ("get", "/organisateur/billets/", {}, 302),
            ("post", "/organisateur/billets/supprimer/1/", {}, 302),
            ("get", "/organisateur/evenements/modifier/1/", {}, 302),
            ("post", "/organisateur/evenements/supprimer/1/", {}, 302),
            ("get", "/organisateur/groupes/modifier/1/", {}, 302),
            ("post", "/organisateur/groupes/supprimer/1/", {}, 302),
            ("get", "/organisateur/hebergements/attribution/", {}, 302),
            (
                "post",
                "/organisateur/hebergements/retirer/",
                {"data": {"id_groupe": 1, "id_hebergement": 1}},
                302,
            ),
            ("get", "/organisateur/evenements/attribution/", {}, 302),
            (
                "post",
                "/organisateur/evenements/retirer/",
                {"data": {"id_groupe": 1, "id_evenement": 1}},
                302,
            ),
            (
                "post",
                "/organisateur/planning/deplacer/",
                {"json": {"id_evenement": 1, "minutes_debut": 60}},
                403,
            ),
        ]
        for method, path, options, expected_status in actions:
            response = getattr(client, method)(path, **options)
            assert response.status_code == expected_status, path
    finally:
        with client.application.app_context():
            utilisateur = db.session.get(Utilisateur, email)
            if utilisateur is not None:
                db.session.delete(utilisateur)
                db.session.commit()


def test_organizer_rejects_unknown_festival_selection(client):
    response = _organizer_client(client).post(
        "/organisateur/",
        data={"id_festival": 999999},
    )

    assert response.status_code == 302


def test_organizer_accepts_valid_festival_selection(client):
    response = _organizer_client(client).post(
        "/organisateur/",
        data={"id_festival": 1},
    )

    assert response.status_code == 302


def test_organizer_can_withdraw_from_active_festival(client):
    response = _organizer_client(client).post(
        "/organisateur/festival/se-retirer/",
        data={"id_festival": 1},
    )

    assert response.status_code == 302

    with client.application.app_context():
        if db.session.get(Organiser, (1, "organisateur")) is None:
            db.session.add(Organiser(id_festival=1, email_user="organisateur"))
            db.session.commit()


def test_organizer_without_festival_assignment_cannot_withdraw(
    client, monkeypatch
):
    email = "organizer-without-assignment@example.com"
    with client.application.app_context():
        db.session.add(
            Utilisateur(
                email_user=email,
                mdp_user="temporary-password",
                id_role=2,
            )
        )
        db.session.commit()

    def active_festival_without_assignment():
        festival = db.session.get(Festival, 1)
        return [festival], festival, None

    monkeypatch.setattr(
        "app.organisateur.routes.recupFestActif",
        active_festival_without_assignment,
    )
    try:
        with client.session_transaction() as session:
            session["_user_id"] = email
            session["_fresh"] = True
            session["festival_actif_id"] = 1

        response = client.post(
            "/organisateur/festival/se-retirer/",
            data={"id_festival": 1},
        )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Organiser, (1, email)) is None
    finally:
        with client.application.app_context():
            utilisateur = db.session.get(Utilisateur, email)
            if utilisateur is not None:
                db.session.delete(utilisateur)
                db.session.commit()


def test_organizer_withdrawal_keeps_assignment_when_commit_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/festival/se-retirer/",
        data={"id_festival": 1},
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Organiser, (1, "organisateur")) is not None


def test_organizer_rejects_invalid_festival_withdrawal(client):
    response = _organizer_client(client).post(
        "/organisateur/festival/se-retirer/",
        data={"id_festival": 999999},
    )

    assert response.status_code == 302


@pytest.mark.parametrize("price", ["invalid", "-1"])
def test_organizer_rejects_invalid_ticket_price(client, price):
    response = _organizer_client(client).post(
        "/organisateur/billets/",
        data={"prixBillet": price},
    )

    assert response.status_code == 302


def test_organizer_ticket_price_remains_when_commit_fails(client, monkeypatch):
    with client.application.app_context():
        original_price = db.session.get(Festival, 1).prixBillet

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/billets/",
        data={"prixBillet": "99.99"},
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Festival, 1).prixBillet == original_price


def test_organizer_rejects_missing_planning_data(client):
    response = _organizer_client(client).post(
        "/organisateur/planning/deplacer/",
        json={},
    )

    assert response.status_code == 400


def test_organizer_rejects_unknown_planning_event(client):
    response = _organizer_client(client).post(
        "/organisateur/planning/deplacer/",
        json={"id_evenement": 999999, "minutes_debut": 60},
    )

    assert response.status_code == 404


@pytest.mark.parametrize("minutes", [-1, 1500])
def test_organizer_rejects_planning_outside_day(client, minutes):
    response = _organizer_client(client).post(
        "/organisateur/planning/deplacer/",
        json={"id_evenement": 1, "minutes_debut": minutes},
    )

    assert response.status_code == 400


def test_organizer_can_move_event_in_planning(client):
    client = _organizer_client(client)
    with client.application.app_context():
        event = db.session.get(Evenement, 1)
        original_start = event.date_debut_evenement

    try:
        response = client.post(
            "/organisateur/planning/deplacer/",
            json={"id_evenement": 1, "minutes_debut": 600},
        )
        assert response.status_code == 200
        assert response.get_json()["ok"] is True
    finally:
        with client.application.app_context():
            db.session.get(Evenement, 1).date_debut_evenement = original_start
            db.session.commit()


def test_organizer_rejects_event_before_festival_start(client):
    client = _organizer_client(client)
    with client.application.app_context():
        event = db.session.get(Evenement, 1)
        original_start = event.date_debut_evenement
        event.date_debut_evenement = datetime(2026, 11, 16, 18)
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/planning/deplacer/",
            json={"id_evenement": 1, "minutes_debut": 600},
        )
        assert response.status_code == 400
    finally:
        with client.application.app_context():
            db.session.get(Evenement, 1).date_debut_evenement = original_start
            db.session.commit()


def test_organizer_rejects_event_after_festival_end(client):
    client = _organizer_client(client)
    with client.application.app_context():
        event = db.session.get(Evenement, 1)
        original_start = event.date_debut_evenement
        event.date_debut_evenement = datetime(2026, 11, 21, 18)
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/planning/deplacer/",
            json={"id_evenement": 1, "minutes_debut": 600},
        )
        assert response.status_code == 400
    finally:
        with client.application.app_context():
            db.session.get(Evenement, 1).date_debut_evenement = original_start
            db.session.commit()


def test_organizer_rejects_planning_overlap(client):
    client = _organizer_client(client)
    with client.application.app_context():
        event = db.session.get(Evenement, 2)
        original_start = event.date_debut_evenement
        event.date_debut_evenement = datetime(2026, 11, 17, 20)
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/planning/deplacer/",
            json={"id_evenement": 1, "minutes_debut": 1140},
        )
        assert response.status_code == 409
    finally:
        with client.application.app_context():
            db.session.get(Evenement, 2).date_debut_evenement = original_start
            db.session.commit()


def test_organizer_rejects_group_overlap_at_different_venues(client):
    client = _organizer_client(client)
    with client.application.app_context():
        event = db.session.get(Evenement, 2)
        original_start = event.date_debut_evenement
        original_venue = event.id_lieu
        event.date_debut_evenement = datetime(2026, 11, 17, 20)
        event.id_lieu = 2
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/planning/deplacer/",
            json={"id_evenement": 1, "minutes_debut": 1140},
        )
        assert response.status_code == 409
        assert "groupe joue déjà" in response.get_json()["message"]
    finally:
        with client.application.app_context():
            event = db.session.get(Evenement, 2)
            event.date_debut_evenement = original_start
            event.id_lieu = original_venue
            db.session.commit()


def test_organizer_planning_move_returns_server_error_on_commit_failure(
    client, monkeypatch
):
    with client.application.app_context():
        original_start = db.session.get(Evenement, 1).date_debut_evenement

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/planning/deplacer/",
        json={"id_evenement": 1, "minutes_debut": 600},
    )

    assert response.status_code == 500
    with client.application.app_context():
        assert db.session.get(Evenement, 1).date_debut_evenement == original_start


def test_organizer_planning_ignores_unscheduled_other_events(client):
    client = _organizer_client(client)
    with client.application.app_context():
        event = db.session.get(Evenement, 2)
        original_other_start = event.date_debut_evenement
        original_target_start = db.session.get(Evenement, 1).date_debut_evenement
        event.date_debut_evenement = None
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/planning/deplacer/",
            json={"id_evenement": 1, "minutes_debut": 600},
        )
        assert response.status_code == 200
        assert response.get_json()["ok"] is True
    finally:
        with client.application.app_context():
            db.session.get(Evenement, 1).date_debut_evenement = original_target_start
            db.session.get(Evenement, 2).date_debut_evenement = original_other_start
            db.session.commit()


@pytest.mark.parametrize("query", ["?semaine=invalid", "?semaine=2026-11-24"])
def test_organizer_planning_accepts_week_selection(client, query):
    response = _organizer_client(client).get(f"/organisateur/planning/{query}")

    assert response.status_code == 200


@pytest.mark.parametrize("query", ["?semaine=2026-10-01", "?semaine=2027-01-01"])
def test_organizer_planning_clamps_week_to_festival(client, query):
    response = _organizer_client(client).get(f"/organisateur/planning/{query}")

    assert response.status_code == 200


@pytest.mark.parametrize("with_scheduled_events", [True, False])
def test_organizer_planning_without_festival_dates_uses_available_dates(
    client, with_scheduled_events
):
    client = _organizer_client(client)
    with client.application.app_context():
        festival = db.session.get(Festival, 1)
        original_dates = (
            festival.date_debut_festival,
            festival.date_fin_festival,
        )
        events = db.session.execute(
            db.select(Evenement)
            .join(Se_derouler, Se_derouler.id_evenement == Evenement.id_evenement)
            .where(Se_derouler.id_festival == 1)
        ).scalars().all()
        original_event_dates = {
            event.id_evenement: event.date_debut_evenement for event in events
        }
        festival.date_debut_festival = None
        festival.date_fin_festival = None
        if not with_scheduled_events:
            for event in events:
                event.date_debut_evenement = None
        db.session.commit()

    try:
        assert client.get("/organisateur/planning/").status_code == 200
    finally:
        with client.application.app_context():
            festival = db.session.get(Festival, 1)
            festival.date_debut_festival, festival.date_fin_festival = original_dates
            for event_id, event_date in original_event_dates.items():
                db.session.get(Evenement, event_id).date_debut_evenement = event_date
            db.session.commit()


def test_organizer_planning_handles_reversed_festival_dates(client):
    client = _organizer_client(client)
    with client.application.app_context():
        festival = db.session.get(Festival, 1)
        original_dates = (
            festival.date_debut_festival,
            festival.date_fin_festival,
        )
        festival.date_debut_festival = date(2026, 11, 20)
        festival.date_fin_festival = date(2026, 11, 17)
        db.session.commit()

    try:
        assert client.get("/organisateur/planning/").status_code == 200
    finally:
        with client.application.app_context():
            festival = db.session.get(Festival, 1)
            festival.date_debut_festival, festival.date_fin_festival = original_dates
            db.session.commit()


def test_organizer_can_change_password(client):
    client = _organizer_client(client)
    with client.application.app_context():
        user = db.session.get(Utilisateur, "organisateur")
        original_password = user.mdp_user

    try:
        response = client.post(
            "/organisateur/compte/mdp/",
            data={"mdp_user": "temporary-organizer-password"},
        )
        assert response.status_code == 302
    finally:
        with client.application.app_context():
            db.session.get(Utilisateur, "organisateur").mdp_user = original_password
            db.session.commit()


def test_organizer_can_delete_account(client):
    email = "temporary-organizer-deletion@example.com"
    with client.application.app_context():
        db.session.add(
            Utilisateur(
                email_user=email,
                mdp_user="temporary-password",
                id_role=2,
            )
        )
        db.session.commit()

    try:
        with client.session_transaction() as session:
            session["_user_id"] = email
            session["_fresh"] = True

        response = client.post("/organisateur/compte/supprimer/")

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Utilisateur, email) is None
    finally:
        with client.application.app_context():
            utilisateur = db.session.get(Utilisateur, email)
            if utilisateur is not None:
                db.session.delete(utilisateur)
                db.session.commit()


@pytest.mark.parametrize(
    "path",
    [
        "/organisateur/hebergements/supprimer/999999/",
        "/organisateur/billets/supprimer/999999/",
        "/organisateur/evenements/supprimer/999999/",
        "/organisateur/groupes/supprimer/999999/",
        "/organisateur/evenements/modifier/999999/",
        "/organisateur/groupes/modifier/2/",
        "/organisateur/hebergements/modifier/999999/",
    ],
)
def test_organizer_unknown_records_are_not_deleted(client, path):
    assert _organizer_client(client).post(path).status_code == 302


@pytest.mark.parametrize(
    ("path", "model", "record_id"),
    [
        ("/organisateur/hebergements/supprimer/1/", Hebergement, 1),
        ("/organisateur/evenements/supprimer/1/", Evenement, 1),
    ],
)
def test_organizer_delete_rolls_back_when_commit_fails(
    client, monkeypatch, path, model, record_id
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(path)

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(model, record_id) is not None


def test_organizer_can_delete_temporary_ticket(client):
    email = "temporary-ticket-holder@example.com"
    with client.application.app_context():
        db.session.add(
            Utilisateur(
                email_user=email,
                mdp_user="temporary-password",
                id_role=4,
            )
        )
        ticket = Billet(id_billet=None, id_festival=1, email_user=email)
        db.session.add(ticket)
        db.session.commit()
        ticket_id = ticket.id_billet

    try:
        response = _organizer_client(client).post(
            f"/organisateur/billets/supprimer/{ticket_id}/"
        )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Billet, ticket_id) is None
    finally:
        with client.application.app_context():
            ticket = db.session.get(Billet, ticket_id)
            utilisateur = db.session.get(Utilisateur, email)
            if ticket is not None:
                db.session.delete(ticket)
            if utilisateur is not None:
                db.session.delete(utilisateur)
            db.session.commit()


def test_organizer_ticket_remains_when_delete_commit_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/billets/supprimer/5/"
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Billet, 5) is not None


@pytest.mark.parametrize(
    "path",
    [
        "/organisateur/hebergements/attribuer/",
        "/organisateur/evenements/attribuer/",
    ],
)
def test_organizer_rejects_invalid_attribution(client, path):
    assert _organizer_client(client).post(path, data={}).status_code == 302


def test_organizer_can_assign_and_remove_accommodation(client):
    client = _organizer_client(client)
    data = {"id_groupe": 1, "id_hebergement": 4}

    add_response = client.post("/organisateur/hebergements/attribuer/", data=data)
    remove_response = client.post("/organisateur/hebergements/retirer/", data=data)

    assert add_response.status_code == 302
    assert remove_response.status_code == 302


def test_organizer_rejects_accommodation_assignment_over_capacity(client):
    client = _organizer_client(client)
    with client.application.app_context():
        accommodation = db.session.get(Hebergement, 2)
        original_capacity = accommodation.capacite_max
        accommodation.capacite_max = 3
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/hebergements/attribuer/",
            data={"id_groupe": 1, "id_hebergement": 2},
        )
        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(habiter, (1, 2)) is None
    finally:
        with client.application.app_context():
            db.session.get(Hebergement, 2).capacite_max = original_capacity
            db.session.commit()


def test_organizer_accommodation_assignment_rolls_back_when_commit_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/hebergements/attribuer/",
        data={"id_groupe": 1, "id_hebergement": 4},
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(habiter, (1, 4)) is None


def test_organizer_accommodation_assignment_remains_when_removal_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/hebergements/retirer/",
        data={"id_groupe": 1, "id_hebergement": 1},
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(habiter, (1, 1)) is not None


def test_organizer_can_assign_and_remove_event(client):
    client = _organizer_client(client)
    data = {
        "id_groupe": 1,
        "id_evenement": 3,
        "temps_montage": "00:30",
        "temps_demontage": "00:30",
    }

    add_response = client.post("/organisateur/evenements/attribuer/", data=data)
    remove_response = client.post("/organisateur/evenements/retirer/", data=data)

    assert add_response.status_code == 302
    assert remove_response.status_code == 302


def test_organizer_rejects_duplicate_event_assignment(client):
    response = _organizer_client(client).post(
        "/organisateur/evenements/attribuer/",
        data={"id_groupe": 1, "id_evenement": 1},
    )

    assert response.status_code == 302


def test_organizer_event_assignment_page_handles_unscheduled_event(client):
    with client.application.app_context():
        event = Evenement(
            id_evenement=None,
            nom_evenement="Unscheduled temporary event",
            date_debut_evenement=None,
            duree=time(1),
            est_gratuit=True,
            necessite_preinscription=False,
            est_public=True,
            id_lieu=None,
        )
        db.session.add(event)
        db.session.flush()
        event_id = event.id_evenement
        db.session.add(Se_derouler(id_evenement=event_id, id_festival=1))
        db.session.commit()

    try:
        response = _organizer_client(client).get(
            "/organisateur/evenements/attribution/"
        )
        assert response.status_code == 200
    finally:
        with client.application.app_context():
            db.session.delete(
                db.session.get(Se_derouler, (event_id, 1))
            )
            db.session.delete(db.session.get(Evenement, event_id))
            db.session.commit()


def test_organizer_skips_unscheduled_existing_group_event(client):
    client = _organizer_client(client)
    with client.application.app_context():
        event = db.session.get(Evenement, 2)
        original_start = event.date_debut_evenement
        event.date_debut_evenement = None
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/evenements/attribuer/",
            data={"id_groupe": 1, "id_evenement": 3},
        )
        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Se_produire, (1, 3)) is not None
        assert client.post(
            "/organisateur/evenements/retirer/",
            data={"id_groupe": 1, "id_evenement": 3},
        ).status_code == 302
    finally:
        with client.application.app_context():
            assignment = db.session.get(Se_produire, (1, 3))
            if assignment is not None:
                db.session.delete(assignment)
            db.session.get(Evenement, 2).date_debut_evenement = original_start
            db.session.commit()


def test_organizer_rejects_overlapping_event_for_group(client):
    client = _organizer_client(client)
    with client.application.app_context():
        event = db.session.get(Evenement, 3)
        original_start = event.date_debut_evenement
        event.date_debut_evenement = datetime(2026, 11, 18, 20)
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/evenements/attribuer/",
            data={"id_groupe": 1, "id_evenement": 3},
        )
        assert response.status_code == 302
    finally:
        with client.application.app_context():
            db.session.get(Evenement, 3).date_debut_evenement = original_start
            db.session.commit()


def test_organizer_accommodation_creation_rolls_back_when_commit_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/hebergements/ajouter/",
        data={
            "nom_hebergement": "Failed organizer accommodation",
            "adresse_hebergement": "Temporary address",
            "capacite_max": "10",
        },
    )

    assert response.status_code == 200
    with client.application.app_context():
        accommodation = db.session.execute(
            db.select(Hebergement).where(
                Hebergement.nom_hebergement == "Failed organizer accommodation"
            )
        ).scalar_one_or_none()
        assert accommodation is None


def test_organizer_accommodation_modification_rolls_back_when_commit_fails(
    client, monkeypatch
):
    with client.application.app_context():
        accommodation = db.session.get(Hebergement, 1)
        original = (
            accommodation.nom_hebergement,
            accommodation.adresse_hebergement,
            accommodation.capacite_max,
        )

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/hebergements/modifier/1/",
        data={
            "nom_hebergement": "Failed organizer modification",
            "adresse_hebergement": "Changed address",
            "capacite_max": "20",
        },
    )

    assert response.status_code == 200
    with client.application.app_context():
        accommodation = db.session.get(Hebergement, 1)
        assert (
            accommodation.nom_hebergement,
            accommodation.adresse_hebergement,
            accommodation.capacite_max,
        ) == original


def test_organizer_event_creation_rolls_back_when_commit_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/evenements/ajouter/",
        data={
            "nom_evenement": "Failed temporary organizer event",
            "date_debut_evenement": "2026-11-18 18:00:00",
            "duree": "01:00",
            "id_lieu": "1",
        },
    )

    assert response.status_code == 200
    with client.application.app_context():
        event = db.session.execute(
            db.select(Evenement).where(
                Evenement.nom_evenement == "Failed temporary organizer event"
            )
        ).scalar_one_or_none()
        assert event is None


def test_organizer_event_modification_rolls_back_when_commit_fails(
    client, monkeypatch
):
    with client.application.app_context():
        event = db.session.get(Evenement, 1)
        original = (
            event.nom_evenement,
            event.date_debut_evenement,
            event.duree,
            event.id_lieu,
        )

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/evenements/modifier/1/",
        data={
            "nom_evenement": "Failed event modification",
            "date_debut_evenement": "2026-11-18 18:00:00",
            "duree": "03:00",
            "id_lieu": "2",
        },
    )

    assert response.status_code == 200
    with client.application.app_context():
        event = db.session.get(Evenement, 1)
        assert (
            event.nom_evenement,
            event.date_debut_evenement,
            event.duree,
            event.id_lieu,
        ) == original


def test_organizer_group_modification_rolls_back_when_commit_fails(
    client, monkeypatch
):
    with client.application.app_context():
        original_name = db.session.get(Groupe, 1).nom_groupe

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/groupes/modifier/1/",
        data={"nom_groupe": "Failed organizer group modification"},
    )

    assert response.status_code == 200
    with client.application.app_context():
        assert db.session.get(Groupe, 1).nom_groupe == original_name


def test_organizer_group_remains_in_festival_when_commit_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/groupes/supprimer/1/"
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Participer, (1, 1)) is not None


def test_organizer_can_remove_group_from_festival(client):
    with client.application.app_context():
        participation = db.session.get(Participer, (1, 1))
        original_dates = (
            participation.date_heure_arrive_grp,
            participation.date_heure_depart_grp,
        )

    try:
        response = _organizer_client(client).post(
            "/organisateur/groupes/supprimer/1/"
        )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Participer, (1, 1)) is None
    finally:
        with client.application.app_context():
            if db.session.get(Participer, (1, 1)) is None:
                db.session.add(
                    Participer(
                        id_festival=1,
                        id_groupe=1,
                        date_heure_arrive_grp=original_dates[0],
                        date_heure_depart_grp=original_dates[1],
                    )
                )
                db.session.commit()


def test_organizer_event_assignment_rolls_back_when_commit_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/evenements/attribuer/",
        data={"id_groupe": 1, "id_evenement": 3},
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Se_produire, (1, 3)) is None


def test_organizer_event_assignment_remains_when_removal_fails(
    client, monkeypatch
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = _organizer_client(client).post(
        "/organisateur/evenements/retirer/",
        data={"id_groupe": 1, "id_evenement": 1},
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Se_produire, (1, 1)) is not None


def test_organizer_can_modify_existing_records(client):
    with client.application.app_context():
        hebergement = db.session.get(Hebergement, 1)
        groupe = db.session.get(Groupe, 1)
        evenement = db.session.get(Evenement, 1)
        festival = db.session.get(Festival, 1)
        original = {
            "hebergement": (
                hebergement.nom_hebergement,
                hebergement.adresse_hebergement,
                hebergement.capacite_max,
            ),
            "groupe": (
                groupe.nom_groupe,
                groupe.email_groupe,
                groupe.description_groupe,
                groupe.photos_groupe,
                groupe.lien_reseaux_grp,
                groupe.lien_videos_grp,
            ),
            "evenement": (
                evenement.nom_evenement,
                evenement.date_debut_evenement,
                evenement.duree,
                evenement.id_lieu,
                evenement.est_gratuit,
                evenement.necessite_preinscription,
                evenement.est_public,
            ),
            "prix": festival.prixBillet,
        }

    try:
        responses = [
            _organizer_client(client).post(
                "/organisateur/hebergements/modifier/1/",
                data={
                    "nom_hebergement": "Temporary accommodation",
                    "adresse_hebergement": "Temporary address",
                    "capacite_max": "12",
                },
            ),
            _organizer_client(client).post(
                "/organisateur/groupes/modifier/1/",
                data={
                    "nom_groupe": "Temporary group",
                    "email_groupe": "temporary@example.com",
                    "description_groupe": "Temporary description",
                    "photos_groupe": "photo",
                    "lien_reseaux_grp": "network",
                    "lien_videos_grp": "video",
                },
            ),
            _organizer_client(client).post(
                "/organisateur/evenements/modifier/1/",
                data={
                    "nom_evenement": "Temporary event",
                    "date_debut_evenement": "2026-11-17 18:00:00",
                    "duree": "02:00",
                    "id_lieu": "1",
                    "est_gratuit": "on",
                    "est_public": "on",
                },
            ),
            _organizer_client(client).post(
                "/organisateur/billets/",
                data={"prixBillet": "25"},
            ),
        ]
        assert all(response.status_code == 302 for response in responses)
    finally:
        with client.application.app_context():
            hebergement = db.session.get(Hebergement, 1)
            hebergement.nom_hebergement, hebergement.adresse_hebergement, hebergement.capacite_max = original["hebergement"]
            groupe = db.session.get(Groupe, 1)
            (
                groupe.nom_groupe,
                groupe.email_groupe,
                groupe.description_groupe,
                groupe.photos_groupe,
                groupe.lien_reseaux_grp,
                groupe.lien_videos_grp,
            ) = original["groupe"]
            evenement = db.session.get(Evenement, 1)
            (
                evenement.nom_evenement,
                evenement.date_debut_evenement,
                evenement.duree,
                evenement.id_lieu,
                evenement.est_gratuit,
                evenement.necessite_preinscription,
                evenement.est_public,
            ) = original["evenement"]
            db.session.get(Festival, 1).prixBillet = original["prix"]
            db.session.commit()


def test_organizer_can_create_temporary_records(client):
    client = _organizer_client(client)

    accommodation_response = client.post(
        "/organisateur/hebergements/ajouter/",
        data={
            "nom_hebergement": "Temporary organizer accommodation",
            "adresse_hebergement": "Temporary address",
            "capacite_max": "10",
        },
    )
    event_response = client.post(
        "/organisateur/evenements/ajouter/",
        data={
            "nom_evenement": "Temporary organizer event",
            "date_debut_evenement": "2026-11-18 18:00:00",
            "duree": "02:00",
            "id_lieu": "1",
            "est_gratuit": "on",
            "est_public": "on",
        },
    )

    assert accommodation_response.status_code == 302
    assert event_response.status_code == 302

    with client.application.app_context():
        accommodation = db.session.execute(
            db.select(Hebergement).where(
                Hebergement.nom_hebergement == "Temporary organizer accommodation"
            )
        ).scalar_one_or_none()
        event = db.session.execute(
            db.select(Evenement).where(
                Evenement.nom_evenement == "Temporary organizer event"
            )
        ).scalar_one_or_none()
        accommodation_id = accommodation.id_hebergement if accommodation else None
        event_id = event.id_evenement if event else None

    if accommodation_id is not None:
        assert client.post(
            f"/organisateur/hebergements/supprimer/{accommodation_id}/"
        ).status_code == 302
    if event_id is not None:
        assert client.post(
            f"/organisateur/evenements/supprimer/{event_id}/"
        ).status_code == 302

    with client.application.app_context():
        db.session.execute(
            db.delete(Se_derouler).where(Se_derouler.id_evenement == event_id)
        )
        if event_id is not None:
            event = db.session.get(Evenement, event_id)
            if event is not None:
                db.session.delete(event)
        if accommodation_id is not None:
            accommodation = db.session.get(Hebergement, accommodation_id)
            if accommodation is not None:
                db.session.delete(accommodation)
        db.session.commit()


def test_organizer_parsers_and_duration_helpers():
    assert parserTemps("10:30") == time(10, 30)
    assert parserTemps("10:30:15") == time(10, 30, 15)
    assert parserTemps("") is None
    assert parserDateTps("2026-06-01 10:30:00") == datetime(2026, 6, 1, 10, 30)
    assert dureeEnMinutes(time(1, 15)) == 75
    assert dureeEnMinutes(None) == 60


def test_current_festival_uses_session_and_recent_festival(testapp):
    festivals = [
        Festival(1, "Premier", date(2026, 6, 1), date(2026, 6, 2), 10, 5),
        Festival(2, "Second", date(2026, 6, 3), date(2026, 6, 4), 10, 5),
    ]

    with testapp.test_request_context("/"):
        assert getFestivalActuel([]) is None
        assert getFestivalActuel(festivals) is festivals[0]
        assert getFestivalActuel(festivals) is festivals[0]
        session["festival_actif_id"] = 999
        assert getFestivalActuel(festivals) is festivals[0]

    assert festivalLePlusRecent(festivals[1]) > festivalLePlusRecent(festivals[0])


def test_anonymous_organizer_has_no_festivals(testapp):
    with testapp.test_request_context("/"):
        assert getFestivalsOrganisateur() == []


def test_total_event_schedule_includes_setup_and_teardown():
    event = Evenement(
        1,
        "Concert",
        datetime(2026, 6, 1, 20),
        time(1),
        True,
        False,
        True,
        1,
    )
    event.se_produire = [
        Se_produire(1, 1, time(0, 30), time(0, 15)),
    ]

    assert plageTotaleEvenement(event) == (
        datetime(2026, 6, 1, 19, 30),
        datetime(2026, 6, 1, 21, 15),
    )


def test_no_active_organizer_festival_can_return_json(testapp):
    from app.organisateur.routes import recupFestActif

    with testapp.test_request_context("/"):
        festivals, festival, response = recupFestActif(estJson=True)

    assert festivals is None
    assert festival is None
    assert response[1] == 403


def test_no_active_organizer_festival_redirects(testapp):
    from app.organisateur.routes import recupFestActif

    with testapp.test_request_context("/"):
        festivals, festival, response = recupFestActif()

    assert festivals is None
    assert festival is None
    assert response.status_code == 302


@pytest.mark.parametrize(
    "path",
    [
        "/organisateur/festival/se-retirer/",
        "/organisateur/hebergements/ajouter/",
        "/organisateur/evenements/ajouter/",
        "/organisateur/hebergements/attribuer/",
        "/organisateur/evenements/attribuer/",
    ],
)
def test_organizer_actions_without_festival_redirect(client, path):
    response = client.post(path, data={})

    assert response.status_code == 302
