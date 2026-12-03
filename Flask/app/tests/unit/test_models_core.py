from datetime import date, datetime, time
from decimal import Decimal

import pytest

from app.models import (
    AVOIR_TYPE,
    Affectation_Hebergement,
    Appartenir,
    Billet,
    Enregistrer_favoris,
    Evenement,
    Festival,
    Gerer,
    Groupe,
    Hebergement,
    Lieu,
    Membre,
    Organiser,
    Participer,
    Preference_Groupe,
    Role,
    Se_derouler,
    Se_preinscrire,
    Se_produire,
    Style_musical,
    Utilisateur,
    habiter,
)


@pytest.mark.parametrize(
    ("model", "expected"),
    [
        (
            Groupe(1, "Les Tests", "groupe@example.com", "Description", "photo", "reseaux", "video"),
            "1 - Les Tests - groupe@example.com - Description - photo - reseaux - video",
        ),
        (Membre(2, "Dupont", "Alice", "Guitare"), "Dupont Alice - Guitare"),
        (Appartenir(2, 1), "Appartenir: 2 - 1"),
        (Hebergement(3, "Hôtel", "1 rue Test", 20), "Hôtel - 1 rue Test - Capacité: 20"),
        (
            Affectation_Hebergement(1, 3, date(2026, 6, 1)),
            "Affectation_Hebergement: 1 - 3 - 2026-06-01",
        ),
        (habiter(1, 3), "habiter: 1 - 3"),
        (
            Festival(4, "Fest Test", date(2026, 6, 1), date(2026, 6, 2), 100, Decimal("12.50")),
            "Fest Test - 2026-06-01 to 2026-06-02",
        ),
        (
            Participer(4, 1, datetime(2026, 6, 1, 10), datetime(2026, 6, 2, 18)),
            "Participer: 4 - 1 - 2026-06-01 10:00:00 - 2026-06-02 18:00:00",
        ),
        (Lieu(5, "Scène", 500), "Scène - Jauge: 500"),
        (
            Evenement(6, "Concert", datetime(2026, 6, 1, 20), time(2), True, False, True, 5),
            "Concert - 2026-06-01 20:00:00",
        ),
        (Se_produire(1, 6, time(1), time(2)), "Se_Produire: 1 - 6 - 01:00:00 - 02:00:00"),
        (Se_derouler(6, 4), "Se_derouler: 6 - 4"),
        (Role(1, "Administrateur"), "Administrateur - 1"),
        (Utilisateur("user@example.com", "hash", 4), "user@example.com - rôle 4"),
        (Enregistrer_favoris(1, "user@example.com"), "Enregistrer_favoris: 1 - user@example.com"),
        (Se_preinscrire(6, "user@example.com"), "Se_preinscrire: 6 - user@example.com"),
        (Billet(7, 4, "user@example.com"), "Billet: 7"),
        (Style_musical(8, "Rock"), "Style_musical: 8 - Rock"),
        (AVOIR_TYPE(1, 8), "AVOIR_TYPE: 1 - 8"),
        (Gerer(1, "user@example.com"), "Gerer: 1 - user@example.com"),
        (Organiser(4, "user@example.com"), "Organiser: 4 - user@example.com"),
    ],
)
def test_model_string_representation(model, expected):
    assert str(model) == expected


def test_user_identity():
    user = Utilisateur("user@example.com", "hash", 4)

    assert user.get_id() == "user@example.com"
    assert user.is_authenticated


def test_festival_photo_is_optional():
    festival = Festival(1, "Festival", date(2026, 1, 1), date(2026, 1, 2), 10, 5)

    assert festival.lienPhoto is None


def test_group_preference_initializes_fields():
    preference = Preference_Groupe(3, "user@example.com", -1)

    assert preference.id_groupe == 3
    assert preference.email_user == "user@example.com"
    assert preference.note == -1
