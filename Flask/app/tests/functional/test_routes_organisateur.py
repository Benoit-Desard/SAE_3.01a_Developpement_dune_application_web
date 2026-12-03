import pytest
from datetime import date, datetime, time
from flask import session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app import db
from app.models import (
    Affectation_Hebergement,
    Appartenir,
    Hebergement,
    Groupe,
    Membre,
    Organiser,
    Participer,
    Se_derouler,
    Utilisateur,
    habiter,
)

from app.models import Billet, Evenement, Festival, Se_produire
from app.organisateur.routes import (
    dateEtMinutesPlanning,
    dureeEnMinutes,
    evenementDansPlageHoraire,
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


def test_organizer_accommodation_page_recovers_from_invalid_and_out_of_range_dates(
    client,
):
    client = _organizer_client(client)

    invalid = client.get(
        "/organisateur/hebergements/attribution/?date=not-a-date"
    )
    outside_festival = client.get(
        "/organisateur/hebergements/attribution/?date=2026-11-16"
    )

    assert invalid.status_code == outside_festival.status_code == 200


def test_organizer_rejects_events_outside_festival_schedule(client):
    client = _organizer_client(client)
    create_response = client.post(
        "/organisateur/evenements/ajouter/",
        data={
            "nom_evenement": "Event before festival hours",
            "date_debut_evenement": "2026-11-17 07:00:00",
            "duree": "01:00",
            "id_lieu": "1",
        },
    )
    modify_response = client.post(
        "/organisateur/evenements/modifier/1/",
        data={
            "nom_evenement": "Event outside festival dates",
            "date_debut_evenement": "2026-11-16 18:00:00",
            "duree": "01:00",
            "id_lieu": "1",
        },
    )

    assert create_response.status_code == modify_response.status_code == 200


def test_planning_helpers_handle_early_morning_and_festival_boundaries(client):
    with client.application.app_context():
        festival = db.session.get(Festival, 1)

    assert dateEtMinutesPlanning(datetime(2026, 11, 18, 2)) == (
        date(2026, 11, 17),
        1080,
    )
    assert evenementDansPlageHoraire(None, time(1), festival)
    assert evenementDansPlageHoraire(
        datetime(2026, 11, 18, 2), time(2), festival
    )
    assert not evenementDansPlageHoraire(
        datetime(2026, 11, 17, 7), time(1), festival
    )
    assert not evenementDansPlageHoraire(
        datetime(2026, 11, 16, 12), time(1), festival
    )
    assert not evenementDansPlageHoraire(
        datetime(2026, 11, 21, 12), time(1), festival
    )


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


@pytest.fixture
def daily_allocation_client(client):
    client = _organizer_client(client)
    date_hebergement = date(2026, 11, 17)
    with client.application.app_context():
        existing_daily = db.session.execute(
            db.select(Affectation_Hebergement).where(
                Affectation_Hebergement.date_hebergement == date_hebergement
            )
        ).scalars().all()
        daily_values = [
            (
                assignment.id_groupe,
                assignment.id_hebergement,
                assignment.date_hebergement,
            )
            for assignment in existing_daily
        ]
        for assignment in existing_daily:
            db.session.delete(assignment)

        legacy = db.session.get(habiter, (1, 1))
        had_legacy_assignment = legacy is not None
        if legacy:
            db.session.delete(legacy)
        db.session.commit()

    yield client, date_hebergement

    with client.application.app_context():
        assignments = db.session.execute(
            db.select(Affectation_Hebergement).where(
                Affectation_Hebergement.date_hebergement == date_hebergement
            )
        ).scalars().all()
        for assignment in assignments:
            db.session.delete(assignment)
        for group_id, accommodation_id, assigned_date in daily_values:
            db.session.add(
                Affectation_Hebergement(
                    group_id, accommodation_id, assigned_date
                )
            )
        if had_legacy_assignment and db.session.get(habiter, (1, 1)) is None:
            db.session.add(habiter(1, 1))
        db.session.commit()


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


def test_organizer_rejects_invalid_planning_date(client):
    response = _organizer_client(client).post(
        "/organisateur/planning/deplacer/",
        json={
            "id_evenement": 1,
            "minutes_debut": 60,
            "date_iso": "not-a-date",
        },
    )

    assert response.status_code == 400


def test_organizer_rejects_unknown_planning_event(client):
    response = _organizer_client(client).post(
        "/organisateur/planning/deplacer/",
        json={
            "id_evenement": 999999,
            "minutes_debut": 60,
            "date_iso": "2026-11-17",
        },
    )

    assert response.status_code == 404


@pytest.mark.parametrize("minutes", [-1, 1500])
def test_organizer_rejects_planning_outside_day(client, minutes):
    response = _organizer_client(client).post(
        "/organisateur/planning/deplacer/",
        json={
            "id_evenement": 1,
            "minutes_debut": minutes,
            "date_iso": "2026-11-17",
        },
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
            json={
                "id_evenement": 1,
                "minutes_debut": 600,
                "date_iso": "2026-11-17",
            },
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
            json={
                "id_evenement": 1,
                "minutes_debut": 600,
                "date_iso": "2026-11-16",
            },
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
            json={
                "id_evenement": 1,
                "minutes_debut": 600,
                "date_iso": "2026-11-21",
            },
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
            json={
                "id_evenement": 1,
                "minutes_debut": 720,
                "date_iso": "2026-11-17",
            },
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
            json={
                "id_evenement": 1,
                "minutes_debut": 720,
                "date_iso": "2026-11-17",
            },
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
        json={
            "id_evenement": 1,
            "minutes_debut": 600,
            "date_iso": "2026-11-17",
        },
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
            json={
                "id_evenement": 1,
                "minutes_debut": 600,
                "date_iso": "2026-11-17",
            },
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
    email = "functional-organizer-ticket@example.com"
    with client.application.app_context():
        db.session.add(Utilisateur(email, "test-password", 2))
        ticket = Billet(None, 1, email)
        db.session.add(ticket)
        db.session.commit()
        ticket_id = ticket.id_billet

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    try:
        with monkeypatch.context() as patch:
            patch.setattr(db.session, "commit", fail_commit)
            response = _organizer_client(client).post(
                f"/organisateur/billets/supprimer/{ticket_id}/"
            )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Billet, ticket_id) is not None
    finally:
        with client.application.app_context():
            ticket = db.session.get(Billet, ticket_id)
            if ticket:
                db.session.delete(ticket)
            user = db.session.get(Utilisateur, email)
            if user:
                db.session.delete(user)
            db.session.commit()


@pytest.mark.parametrize(
    "path",
    [
        "/organisateur/hebergements/attribuer/",
        "/organisateur/evenements/attribuer/",
    ],
)
def test_organizer_rejects_invalid_attribution(client, path):
    assert _organizer_client(client).post(path, data={}).status_code == 302


def test_organizer_can_remove_legacy_accommodation(client):
    try:
        response = _organizer_client(client).post(
            "/organisateur/hebergements/retirer/",
            data={"id_groupe": 1, "id_hebergement": 1},
        )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(habiter, (1, 1)) is None
    finally:
        with client.application.app_context():
            if db.session.get(habiter, (1, 1)) is None:
                db.session.add(habiter(1, 1))
            db.session.commit()


def test_organizer_can_assign_and_remove_daily_accommodation(
    daily_allocation_client,
):
    client, assigned_date = daily_allocation_client
    data = {
        "id_groupe": 1,
        "id_hebergement": 1,
        "date_hebergement": assigned_date.isoformat(),
    }

    assigned = client.post(
        "/organisateur/hebergements/attribuer/", data=data
    )
    with client.application.app_context():
        assert db.session.get(
            Affectation_Hebergement, (1, assigned_date)
        ) is not None
    assert client.get(
        f"/organisateur/hebergements/attribution/?date={assigned_date.isoformat()}"
    ).status_code == 200

    removed = client.post("/organisateur/hebergements/retirer/", data=data)

    assert assigned.status_code == removed.status_code == 302
    with client.application.app_context():
        assert db.session.get(
            Affectation_Hebergement, (1, assigned_date)
        ) is None


@pytest.mark.parametrize(
    "data",
    [
        {
            "id_groupe": 1,
            "id_hebergement": 1,
            "date_hebergement": "invalid",
        },
        {
            "id_groupe": 999999,
            "id_hebergement": 1,
            "date_hebergement": "2026-11-17",
        },
        {
            "id_groupe": 1,
            "id_hebergement": 1,
            "date_hebergement": "2026-11-16",
        },
        {
            "id_groupe": 1,
            "id_hebergement": 2,
            "date_hebergement": "2026-11-17",
        },
    ],
)
def test_organizer_rejects_invalid_daily_accommodation_assignments(
    daily_allocation_client, data
):
    client, _ = daily_allocation_client

    response = client.post("/organisateur/hebergements/attribuer/", data=data)

    assert response.status_code == 302


def test_organizer_rejects_duplicate_daily_accommodation_assignment(
    daily_allocation_client,
):
    client, assigned_date = daily_allocation_client
    with client.application.app_context():
        db.session.add(Affectation_Hebergement(1, 1, assigned_date))
        db.session.commit()

    response = client.post(
        "/organisateur/hebergements/attribuer/",
        data={
            "id_groupe": 1,
            "id_hebergement": 1,
            "date_hebergement": assigned_date.isoformat(),
        },
    )

    assert response.status_code == 302


def test_organizer_rejects_daily_assignment_over_capacity(
    daily_allocation_client,
):
    client, assigned_date = daily_allocation_client
    with client.application.app_context():
        accommodation = db.session.get(Hebergement, 1)
        original_capacity = accommodation.capacite_max
        accommodation.capacite_max = 1
        db.session.add(Affectation_Hebergement(4, 1, assigned_date))
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/hebergements/attribuer/",
            data={
                "id_groupe": 1,
                "id_hebergement": 1,
                "date_hebergement": assigned_date.isoformat(),
            },
        )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(
                Affectation_Hebergement, (1, assigned_date)
            ) is None
    finally:
        with client.application.app_context():
            db.session.get(Hebergement, 1).capacite_max = original_capacity
            db.session.commit()


@pytest.mark.parametrize("error_type", ["integrity", "database"])
def test_daily_accommodation_assignment_rolls_back_on_commit_failure(
    daily_allocation_client, monkeypatch, error_type
):
    client, assigned_date = daily_allocation_client

    def fail_commit():
        if error_type == "integrity":
            raise IntegrityError("statement", {}, Exception("duplicate"))
        raise SQLAlchemyError("simulated failure")

    with monkeypatch.context() as patch:
        patch.setattr(db.session, "commit", fail_commit)
        response = client.post(
            "/organisateur/hebergements/attribuer/",
            data={
                "id_groupe": 1,
                "id_hebergement": 1,
                "date_hebergement": assigned_date.isoformat(),
            },
        )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(
            Affectation_Hebergement, (1, assigned_date)
        ) is None


def test_organizer_daily_accommodation_removal_rejects_mismatched_hebergement(
    daily_allocation_client,
):
    client, assigned_date = daily_allocation_client
    with client.application.app_context():
        db.session.add(Affectation_Hebergement(1, 1, assigned_date))
        db.session.commit()

    response = client.post(
        "/organisateur/hebergements/retirer/",
        data={
            "id_groupe": 1,
            "id_hebergement": 2,
            "date_hebergement": assigned_date.isoformat(),
        },
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(
            Affectation_Hebergement, (1, assigned_date)
        ) is not None


def test_organizer_daily_accommodation_removal_rolls_back_on_commit_failure(
    daily_allocation_client, monkeypatch
):
    client, assigned_date = daily_allocation_client
    with client.application.app_context():
        db.session.add(Affectation_Hebergement(1, 1, assigned_date))
        db.session.commit()

    def fail_commit():
        raise SQLAlchemyError("simulated failure")

    with monkeypatch.context() as patch:
        patch.setattr(db.session, "commit", fail_commit)
        response = client.post(
            "/organisateur/hebergements/retirer/",
            data={
                "id_groupe": 1,
                "id_hebergement": 1,
                "date_hebergement": assigned_date.isoformat(),
            },
        )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(
            Affectation_Hebergement, (1, assigned_date)
        ) is not None


def test_organizer_daily_accommodation_removal_rejects_invalid_date(client):
    response = _organizer_client(client).post(
        "/organisateur/hebergements/retirer/",
        data={
            "id_groupe": 1,
            "id_hebergement": 1,
            "date_hebergement": "invalid",
        },
    )

    assert response.status_code == 302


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


def test_organizer_daily_assignment_rejects_capacity_reduction(
    daily_allocation_client,
):
    client, assigned_date = daily_allocation_client
    with client.application.app_context():
        member_id = (
            db.session.execute(db.select(db.func.max(Membre.id_membre))).scalar()
            or 0
        ) + 1
        db.session.add(Membre(member_id, "Temporary", "Member", "Guitar"))
        db.session.flush()
        db.session.add(Appartenir(member_id, 1))
        db.session.add(Affectation_Hebergement(1, 1, assigned_date))
        db.session.commit()

    try:
        response = client.post(
            "/organisateur/hebergements/modifier/1/",
            data={
                "nom_hebergement": "Capacity remains unchanged",
                "adresse_hebergement": "Temporary address",
                "capacite_max": "1",
            },
        )

        assert response.status_code == 200
        with client.application.app_context():
            assert db.session.get(Hebergement, 1).capacite_max != 1
    finally:
        with client.application.app_context():
            db.session.execute(
                db.delete(Appartenir).where(Appartenir.id_membre == member_id)
            )
            member = db.session.get(Membre, member_id)
            if member:
                db.session.delete(member)
            db.session.commit()


def test_organizer_blocks_daily_assignment_when_legacy_group_assignment_exists(
    client,
):
    response = _organizer_client(client).post(
        "/organisateur/hebergements/attribuer/",
        data={
            "id_groupe": 1,
            "id_hebergement": 4,
            "date_hebergement": "2026-11-17",
        },
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Affectation_Hebergement, (1, date(2026, 11, 17))) is None


@pytest.mark.parametrize(
    ("path", "data"),
    [
        (
            "/organisateur/hebergements/ajouter/",
            {
                "nom_hebergement": "Invalid capacity accommodation",
                "adresse_hebergement": "Temporary address",
                "capacite_max": "0",
            },
        ),
        (
            "/organisateur/hebergements/modifier/1/",
            {
                "nom_hebergement": "Invalid capacity accommodation",
                "adresse_hebergement": "Temporary address",
                "capacite_max": "0",
            },
        ),
    ],
)
def test_organizer_rejects_non_positive_accommodation_capacity(client, path, data):
    response = _organizer_client(client).post(path, data=data)

    assert response.status_code == 200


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
        raise SQLAlchemyError("simulated commit failure")

    with monkeypatch.context() as patch:
        patch.setattr(db.session, "commit", fail_commit)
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
