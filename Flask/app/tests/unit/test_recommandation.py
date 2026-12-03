from datetime import datetime, time, timedelta
from types import SimpleNamespace

import pytest

from app import app, db
from app.models import (
    Billet,
    Cache_Recommandation,
    Enregistrer_favoris,
    Evenement,
    Festival,
    Preference_Groupe,
    Preference_Style,
    Se_derouler,
    Se_produire,
    Style_musical,
    Utilisateur,
)
from app.recommandation import (
    calculer_score_groupe,
    checkChevauchement,
    getCoefStyle,
    invalider_cache_recommandations,
    invalider_tous_caches_recommandations,
    recommandations,
    transcriptionTemps,
)


@pytest.fixture
def recommendation_user():
    email = "functional-recommendation@example.com"
    with app.app_context():
        with db.engine.begin() as connection:
            for table in (
                "Cache_Recommandation",
                "Preference_Style",
                "Preference_Groupe",
                "Enregistrer_favoris",
                "Billet",
                "Utilisateur",
            ):
                connection.exec_driver_sql(
                    f"DELETE FROM {table} WHERE email_user = ?", (email,)
                )
        with db.session.begin():
            db.session.add(Utilisateur(email, "test-password", 4))

    yield email

    with app.app_context():
        with db.engine.begin() as connection:
            for table in (
                "Cache_Recommandation",
                "Preference_Style",
                "Preference_Groupe",
                "Enregistrer_favoris",
                "Billet",
                "Utilisateur",
            ):
                connection.exec_driver_sql(
                    f"DELETE FROM {table} WHERE email_user = ?", (email,)
                )


def test_time_conversion_and_overlap_boundaries():
    assert transcriptionTemps(None) == timedelta(0)
    assert transcriptionTemps(time(1, 2, 3)) == timedelta(
        hours=1, minutes=2, seconds=3
    )
    assert checkChevauchement(1, 3, 2, 4)
    assert not checkChevauchement(1, 2, 2, 4)
    assert not checkChevauchement(3, 4, 1, 3)


def test_style_coefficient_uses_closest_preference_and_stops_cycles():
    styles = {
        1: SimpleNamespace(id_style_parent=None),
        2: SimpleNamespace(id_style_parent=1),
        3: SimpleNamespace(id_style_parent=2),
    }

    assert getCoefStyle(3, {2: 0.5, 1: 0.25}, styles) == 0.5
    assert getCoefStyle(3, {}, styles) == 1.0
    assert getCoefStyle(99, {}, styles) == 1.0

    styles[1].id_style_parent = 3
    assert getCoefStyle(3, {}, styles) == 1.0


def test_group_score_combines_styles_and_group_rating():
    group = SimpleNamespace(
        id_groupe=7,
        avoir_type=[
            SimpleNamespace(id_style_musical=2),
            SimpleNamespace(id_style_musical=3),
        ],
    )
    styles = {
        1: SimpleNamespace(id_style_parent=None),
        2: SimpleNamespace(id_style_parent=1),
        3: SimpleNamespace(id_style_parent=1),
    }

    assert calculer_score_groupe(group, {2: 0.5, 3: 1.5}, {}, styles) == 1.0
    assert calculer_score_groupe(group, {2: 0.0}, {}, styles) == -1.0
    assert calculer_score_groupe(group, {}, {7: 0}, styles) == -1.0
    assert calculer_score_groupe(group, {}, {7: 1}, styles) == 100.0
    assert calculer_score_groupe(group, {}, {7: -1}, styles) == 0.5
    assert calculer_score_groupe(
        SimpleNamespace(id_groupe=8, avoir_type=[]), {}, {}, styles
    ) == 1.0


def test_recommendation_cache_invalidation_helpers(recommendation_user):
    with app.app_context():
        first = Cache_Recommandation(
            email_user=recommendation_user,
            est_valide=True,
            groupes_ids=[],
            evenements_ids=[],
            festivals_ids=[],
        )
        db.session.add(first)
        db.session.commit()

        invalider_cache_recommandations(recommendation_user)
        invalider_cache_recommandations("missing-user")
        invalider_tous_caches_recommandations()

        assert db.session.get(Cache_Recommandation, recommendation_user).est_valide is False
        db.session.commit()


def test_recommendations_calculate_and_reuse_cached_results(recommendation_user):
    with app.app_context():
        with db.session.begin():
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
            db.session.add(Billet(None, festival_id, recommendation_user))
            db.session.add(Enregistrer_favoris(group_id, recommendation_user))
            event_without_artists = Evenement(
                None,
                "Temporary event without artists",
                datetime(2026, 11, 18, 19),
                time(1),
                True,
                False,
                True,
                None,
            )
            db.session.add(event_without_artists)
            db.session.flush()
            event_without_artists_id = event_without_artists.id_evenement
            db.session.add(Se_derouler(event_without_artists_id, festival_id))

        results = recommandations(recommendation_user)

        assert group_id not in results[0]
        assert event_id in results[1]
        assert event_without_artists_id not in results[1]
        with db.session.begin():
            cache = db.session.get(Cache_Recommandation, recommendation_user)
            assert cache.est_valide is True
            assert (cache.groupes_ids, cache.evenements_ids, cache.festivals_ids) == results

        assert recommandations(recommendation_user) == results
        db.session.delete(db.session.get(Evenement, event_without_artists_id))
        db.session.commit()
