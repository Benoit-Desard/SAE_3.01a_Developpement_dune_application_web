from datetime import datetime, time

import pytest
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app import db
from app.models import (
    AVOIR_TYPE,
    Billet,
    Cache_Recommandation,
    Enregistrer_favoris,
    Evenement,
    Festival,
    Groupe,
    Preference_Style,
    Se_derouler,
    Se_preinscrire,
    Se_produire,
    Style_musical,
    Utilisateur,
)
from app.client.routes import _evenement_preinscriptible, _recommander_evenements


@pytest.fixture
def client_user(client):
    email = "functional-client@example.com"
    with client.application.app_context():
        existing = db.session.get(Utilisateur, email)
        if existing:
            for model in (
                Preference_Style,
                Se_preinscrire,
                Cache_Recommandation,
                Enregistrer_favoris,
                Billet,
            ):
                db.session.execute(
                    db.delete(model).where(model.email_user == email)
                )
            db.session.delete(existing)
            db.session.commit()
        db.session.add(Utilisateur(email, "test-password", 4))
        db.session.commit()

    with client.session_transaction() as session:
        session["_user_id"] = email
        session["_fresh"] = True

    yield email

    with client.application.app_context():
        db.session.execute(
            db.delete(Preference_Style).where(Preference_Style.email_user == email)
        )
        db.session.execute(
            db.delete(Se_preinscrire).where(Se_preinscrire.email_user == email)
        )
        db.session.execute(
            db.delete(Cache_Recommandation).where(
                Cache_Recommandation.email_user == email
            )
        )
        db.session.execute(
            db.delete(Enregistrer_favoris).where(
                Enregistrer_favoris.email_user == email
            )
        )
        db.session.execute(
            db.delete(Billet).where(Billet.email_user == email)
        )
        user = db.session.get(Utilisateur, email)
        if user:
            db.session.delete(user)
        db.session.commit()


@pytest.mark.parametrize(
    "path",
    ["/suggestions/", "/preinscriptions/", "/preferences/styles/"],
)
def test_client_routes_require_authentication(client, path):
    response = client.get(path)

    assert response.status_code == 302
    assert "/connexion/" in response.headers["Location"]


def test_non_client_user_is_forbidden(client):
    with client.session_transaction() as session:
        session["_user_id"] = "organisateur"
        session["_fresh"] = True

    assert client.get("/suggestions/").status_code == 403


@pytest.mark.parametrize(
    "path",
    ["/suggestions/", "/preinscriptions/", "/preferences/styles/"],
)
def test_client_pages_are_accessible_to_client_user(client, client_user, path):
    assert client.get(path).status_code == 200


def test_suggestions_return_empty_when_client_has_no_ticket_or_favorite(
    client, client_user
):
    response = client.get("/suggestions/")

    assert response.status_code == 200


def test_pre_registration_lookup_rejects_missing_past_and_unscheduled_events(
    client, client_user
):
    with client.application.app_context():
        future_event = db.session.execute(
            db.select(Evenement)
            .where(
                Evenement.est_public.is_(True),
                Evenement.necessite_preinscription.is_(True),
                Evenement.date_debut_evenement > db.func.current_timestamp(),
            )
            .order_by(Evenement.date_debut_evenement)
        ).scalars().first()
        assert future_event is not None
        future_id = future_event.id_evenement
        original_start = future_event.date_debut_evenement

        assert _evenement_preinscriptible(999999) is None
        assert _evenement_preinscriptible(1) is None
        assert _evenement_preinscriptible(future_id) is not None

        future_event.date_debut_evenement = None
        db.session.commit()
        assert _evenement_preinscriptible(future_id) is None

        future_event.date_debut_evenement = original_start
        db.session.commit()


def test_event_recommendations_use_favorites_and_purchased_festival(
    client, client_user
):
    with client.application.app_context():
        festival = db.session.execute(db.select(Festival)).scalars().first()
        assert festival is not None
        performance = db.session.execute(
            db.select(Se_produire)
            .join(
                Se_derouler,
                Se_derouler.id_evenement == Se_produire.id_evenement,
            )
            .join(Evenement, Evenement.id_evenement == Se_produire.id_evenement)
            .where(
                Se_derouler.id_festival == festival.id_festival,
                Evenement.est_public.is_(True),
                Evenement.date_debut_evenement.is_not(None),
            )
        ).scalars().first()
        assert performance is not None
        festival_id = festival.id_festival
        event_id = performance.id_evenement
        group_id = performance.id_groupe
        group_name = db.session.get(Groupe, group_id).nom_groupe
        db.session.add(Billet(None, festival_id, client_user))
        db.session.add(Enregistrer_favoris(group_id, client_user))
        db.session.commit()

        recommendations = _recommander_evenements(client_user, [festival])
        assert any(
            item["evenement"].id_evenement == event_id
            and group_name in item["artistes_favoris"]
            and festival.nom_festival in item["festivals"]
            for item in recommendations
        )


def test_event_recommendations_ignore_purchased_festivals_not_in_the_page(
    client, client_user
):
    with client.application.app_context():
        festival = db.session.execute(db.select(Festival)).scalars().first()
        assert festival is not None
        performance = db.session.execute(
            db.select(Se_produire)
            .join(
                Se_derouler,
                Se_derouler.id_evenement == Se_produire.id_evenement,
            )
            .where(Se_derouler.id_festival == festival.id_festival)
        ).scalars().first()
        assert performance is not None
        db.session.add(Billet(None, festival.id_festival, client_user))
        db.session.add(Enregistrer_favoris(performance.id_groupe, client_user))
        db.session.commit()

        assert _recommander_evenements(client_user, []) == []


def test_event_recommendations_skip_events_without_artists(
    client, client_user
):
    with client.application.app_context():
        festival = db.session.execute(db.select(Festival)).scalars().first()
        assert festival is not None
        db.session.add(Billet(None, festival.id_festival, client_user))
        event = Evenement(
            None,
            "Temporary event without artists",
            datetime(2026, 12, 15, 20),
            time(1),
            True,
            False,
            True,
            None,
        )
        db.session.add(event)
        db.session.flush()
        event_id = event.id_evenement
        db.session.add(Se_derouler(event_id, festival.id_festival))
        db.session.add(
            Enregistrer_favoris(
                db.session.execute(db.select(Groupe.id_groupe))
                .scalars()
                .first(),
                client_user,
            )
        )
        db.session.commit()

        try:
            results = _recommander_evenements(
                client_user,
                db.session.execute(db.select(Festival)).scalars().all(),
            )
            assert all(
                item["evenement"].id_evenement != event_id
                for item in results
            )
        finally:
            db.session.execute(
                db.delete(Se_derouler).where(Se_derouler.id_evenement == event_id)
            )
            db.session.delete(db.session.get(Evenement, event_id))
            db.session.commit()


def test_event_recommendations_skip_events_without_relevance(
    client, client_user
):
    with client.application.app_context():
        festival = db.session.execute(db.select(Festival)).scalars().first()
        assert festival is not None

        max_group_id = db.session.execute(
            db.select(db.func.max(Groupe.id_groupe))
        ).scalar() or 0
        max_style_id = db.session.execute(
            db.select(db.func.max(Style_musical.id_style_musical))
        ).scalar() or 0
        artist_id = max_group_id + 1
        favorite_id = max_group_id + 2
        style_id = max_style_id + 1

        style = Style_musical(style_id, "Style temporaire")
        artist = Groupe(
            artist_id,
            "Artiste temporaire",
            "temporary@example.com",
            "Description temporaire",
            None,
            None,
            None,
        )
        favorite = Groupe(
            favorite_id,
            "Favori temporaire",
            "favorite@example.com",
            "Description temporaire",
            None,
            None,
            None,
        )
        event = Evenement(
            None,
            "Evenement sans pertinence",
            datetime(2026, 12, 16, 20),
            time(1),
            True,
            False,
            True,
            None,
        )
        db.session.add_all([style, artist, favorite, event])
        db.session.flush()

        event_id = event.id_evenement
        db.session.add_all([
            AVOIR_TYPE(artist.id_groupe, style.id_style_musical),
            Se_derouler(event_id, festival.id_festival),
            Se_produire(artist.id_groupe, event_id, time(20), time(21)),
            Billet(None, festival.id_festival, client_user),
            Enregistrer_favoris(favorite.id_groupe, client_user),
            Preference_Style(client_user, style.id_style_musical, 0.0),
        ])
        db.session.commit()

        try:
            results = _recommander_evenements(
                client_user,
                db.session.execute(db.select(Festival)).scalars().all(),
            )
            assert all(
                item["evenement"].id_evenement != event_id
                for item in results
            )
        finally:
            db.session.execute(
                db.delete(Se_produire).where(Se_produire.id_evenement == event_id)
            )
            db.session.execute(
                db.delete(Se_derouler).where(Se_derouler.id_evenement == event_id)
            )
            db.session.execute(
                db.delete(AVOIR_TYPE).where(
                    AVOIR_TYPE.id_groupe.in_([artist.id_groupe])
                )
            )
            db.session.execute(
                db.delete(Billet).where(
                    Billet.email_user == client_user,
                    Billet.id_festival == festival.id_festival,
                )
            )
            db.session.execute(
                db.delete(Enregistrer_favoris).where(
                    Enregistrer_favoris.email_user == client_user,
                    Enregistrer_favoris.id_groupe == favorite.id_groupe,
                )
            )
            db.session.execute(
                db.delete(Preference_Style).where(
                    Preference_Style.email_user == client_user,
                    Preference_Style.id_style_musical == style.id_style_musical,
                )
            )
            db.session.execute(db.delete(Evenement).where(Evenement.id_evenement == event_id))
            db.session.execute(
                db.delete(Groupe).where(
                    Groupe.id_groupe.in_([artist.id_groupe, favorite.id_groupe])
                )
            )
            db.session.execute(
                db.delete(Style_musical).where(
                    Style_musical.id_style_musical == style.id_style_musical
                )
            )
            db.session.commit()

def test_pre_registration_rejects_closed_event(client, client_user, monkeypatch):
    monkeypatch.setattr("app.client.routes._evenement_preinscriptible", lambda _: None)

    response = client.post("/preinscriptions/999999/inscrire")
    cancellation = client.post("/preinscriptions/999999/annuler")

    assert response.status_code == 302
    assert cancellation.status_code == 302
    assert response.headers["Location"].endswith("/preinscriptions/")


def test_client_can_register_twice_then_cancel_event(
    client, client_user, monkeypatch
):
    with client.application.app_context():
        event = db.session.execute(db.select(Evenement)).scalars().first()
        assert event is not None
        event_id = event.id_evenement

    monkeypatch.setattr(
        "app.client.routes._evenement_preinscriptible",
        lambda requested_id: event if requested_id == event_id else None,
    )

    first = client.post(f"/preinscriptions/{event_id}/inscrire")
    duplicate = client.post(f"/preinscriptions/{event_id}/inscrire")
    cancelled = client.post(f"/preinscriptions/{event_id}/annuler")
    missing = client.post(f"/preinscriptions/{event_id}/annuler")

    assert first.status_code == duplicate.status_code == 302
    assert cancelled.status_code == missing.status_code == 302
    with client.application.app_context():
        assert db.session.get(Se_preinscrire, (event_id, client_user)) is None


def test_pre_registration_cancellation_rolls_back_on_database_error(
    client, client_user, monkeypatch
):
    with client.application.app_context():
        event = db.session.execute(db.select(Evenement)).scalars().first()
        assert event is not None
        event_id = event.id_evenement
        db.session.add(Se_preinscrire(event_id, client_user))
        db.session.commit()

    monkeypatch.setattr(
        "app.client.routes._evenement_preinscriptible", lambda _: event
    )

    def fail_commit():
        raise SQLAlchemyError("simulated failure")

    with monkeypatch.context() as patch:
        patch.setattr(db.session, "commit", fail_commit)
        response = client.post(f"/preinscriptions/{event_id}/annuler")

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Se_preinscrire, (event_id, client_user)) is not None


def test_pre_registration_rolls_back_on_database_error(
    client, client_user, monkeypatch
):
    with client.application.app_context():
        event = db.session.execute(db.select(Evenement)).scalars().first()
        assert event is not None
        event_id = event.id_evenement

    monkeypatch.setattr(
        "app.client.routes._evenement_preinscriptible", lambda _: event
    )

    def fail_commit():
        raise SQLAlchemyError("simulated failure")

    with monkeypatch.context() as patch:
        patch.setattr(db.session, "commit", fail_commit)
        response = client.post(f"/preinscriptions/{event_id}/inscrire")

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Se_preinscrire, (event_id, client_user)) is None


def test_pre_registration_handles_integrity_error(client, client_user, monkeypatch):
    with client.application.app_context():
        event = db.session.execute(db.select(Evenement)).scalars().first()
        assert event is not None
        event_id = event.id_evenement

    monkeypatch.setattr(
        "app.client.routes._evenement_preinscriptible", lambda _: event
    )

    def fail_commit():
        raise IntegrityError("statement", {}, Exception("duplicate"))

    with monkeypatch.context() as patch:
        patch.setattr(db.session, "commit", fail_commit)
        response = client.post(f"/preinscriptions/{event_id}/inscrire")

    assert response.status_code == 302


def test_style_preferences_reject_missing_or_invalid_selections(
    client, client_user
):
    with client.application.app_context():
        style_ids = db.session.execute(
            db.select(Style_musical.id_style_musical)
        ).scalars().all()
    assert style_ids

    missing = client.post("/preferences/styles/", data={})
    invalid = client.post(
        "/preferences/styles/",
        data={f"style_{style_id}": "invalid" for style_id in style_ids},
    )

    assert missing.status_code == invalid.status_code == 302


def test_style_preferences_can_be_created_updated_and_removed(
    client, client_user
):
    with client.application.app_context():
        style_ids = db.session.execute(
            db.select(Style_musical.id_style_musical).order_by(
                Style_musical.id_style_musical
            )
        ).scalars().all()
        assert len(style_ids) >= 2
        db.session.add(
            Cache_Recommandation(
                email_user=client_user,
                est_valide=True,
                groupes_ids=[],
                evenements_ids=[],
                festivals_ids=[],
            )
        )
        db.session.commit()

    selections = {f"style_{style_id}": "" for style_id in style_ids}
    selections[f"style_{style_ids[0]}"] = "2"
    selections[f"style_{style_ids[1]}"] = "0"
    created = client.post("/preferences/styles/", data=selections)

    with client.application.app_context():
        cache = db.session.get(Cache_Recommandation, client_user)
        assert cache.est_valide is False
        assert db.session.get(Preference_Style, (client_user, style_ids[0])).coefficient == 2.0
        assert db.session.get(Preference_Style, (client_user, style_ids[1])).coefficient == 0.0

    selections[f"style_{style_ids[0]}"] = "0"
    selections[f"style_{style_ids[1]}"] = ""
    updated = client.post("/preferences/styles/", data=selections)

    assert created.status_code == updated.status_code == 302
    with client.application.app_context():
        assert db.session.get(Preference_Style, (client_user, style_ids[0])).coefficient == 0.0
        assert db.session.get(Preference_Style, (client_user, style_ids[1])) is None


def test_style_preferences_roll_back_on_database_error(
    client, client_user, monkeypatch
):
    with client.application.app_context():
        style_ids = db.session.execute(
            db.select(Style_musical.id_style_musical)
        ).scalars().all()
    selections = {f"style_{style_id}": "2" for style_id in style_ids}

    def fail_commit():
        raise SQLAlchemyError("simulated failure")

    with monkeypatch.context() as patch:
        patch.setattr(db.session, "commit", fail_commit)
        response = client.post("/preferences/styles/", data=selections)

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.execute(
            db.select(Preference_Style).where(
                Preference_Style.email_user == client_user
            )
        ).scalars().all() == []
