from datetime import date

import pytest
from app import db
from app.models import (
    Affectation_Hebergement,
    Appartenir,
    Festival,
    Gerer,
    Groupe,
    Hebergement,
    Lieu,
    Membre,
    Organiser,
    Role,
    Utilisateur,
)


@pytest.fixture(autouse=True)
def authenticate_as_administrator(client):
    with client.application.app_context():
        administrator = db.session.execute(
            db.select(Utilisateur).where(Utilisateur.id_role == 1)
        ).scalars().first()
        assert administrator is not None
        email = administrator.email_user

    with client.session_transaction() as session:
        session["_user_id"] = email
        session["_fresh"] = True


def test_administrator_routes_reject_anonymous_users(client):
    with client.session_transaction() as session:
        session.clear()

    response = client.get("/administrateur/")

    assert response.status_code == 302
    assert "/connexion/" in response.headers["Location"]


def test_administrator_routes_reject_non_administrators(client):
    with client.application.app_context():
        organizer = db.session.execute(
            db.select(Utilisateur).where(Utilisateur.id_role == 2)
        ).scalars().first()
        assert organizer is not None
        email = organizer.email_user

    with client.session_transaction() as session:
        session["_user_id"] = email
        session["_fresh"] = True

    assert client.get("/administrateur/").status_code == 403


@pytest.mark.parametrize(
    "path",
    [
        "/administrateur/",
        "/administrateur/organisateurs/",
        "/administrateur/utilisateurs/",
        "/administrateur/festivals/",
        "/administrateur/hebergements/",
        "/administrateur/Groupes/",
        "/administrateur/lieux/",
    ],
)
def test_administrator_pages_are_registered(client, path):
    response = client.get(path)
    assert response.status_code == 200


@pytest.mark.parametrize(
    "path",
    [
        "/administrateur/attribOrganisateur/",
        "/administrateur/hebergements/ajouter/",
        "/administrateur/groupes/ajouter/",
        "/administrateur/festivals/ajouter/",
        "/administrateur/utilisateurs/ajouter/",
        "/administrateur/organisateurs/ajouter/",
        "/administrateur/lieux/ajouter/",
    ],
)
def test_administrator_creation_pages_are_accessible(client, path):
    assert client.get(path).status_code == 200


def test_missing_organizer_assignment_data_redirects(client):
    response = client.post("/administrateur/attribOrganisateur/ajouter/", data={})

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/administrateur/attribOrganisateur/")


def test_removing_unknown_organizer_assignment_redirects(client):
    response = client.post(
        "/administrateur/attribOrganisateur/retirer/",
        data={"id_festival": 999999, "email_user": "unknown@example.com"},
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith(
        "/administrateur/attribOrganisateur/?festival_id=999999"
    )


@pytest.mark.parametrize(
    "path",
    [
        "/administrateur/hebergements/ajouter/",
        "/administrateur/groupes/ajouter/",
        "/administrateur/festivals/ajouter/",
        "/administrateur/utilisateurs/ajouter/",
        "/administrateur/organisateurs/ajouter/",
        "/administrateur/lieux/ajouter/",
    ],
)
def test_administrator_creation_forms_reject_empty_data(client, path):
    response = client.post(path, data={})

    assert response.status_code == 200


def test_hebergement_creation_rejects_invalid_capacity(client):
    response = client.post(
        "/administrateur/hebergements/ajouter/",
        data={
            "nom_hebergement": "Test",
            "adresse_hebergement": "Adresse",
            "capacite_max": "invalid",
        },
    )

    assert response.status_code == 200


def test_hebergement_modification_rejects_capacity_below_daily_assignments(
    client,
):
    with client.application.app_context():
        accommodation = db.session.get(Hebergement, 1)
        original_capacity = accommodation.capacite_max
        member = Membre(None, "Temporary", "Member", "Test")
        db.session.add(member)
        db.session.flush()
        member_id = member.id_membre
        db.session.add(Appartenir(member_id, 1))
        db.session.add(
            Affectation_Hebergement(1, 1, date(2026, 11, 17))
        )
        db.session.commit()

    try:
        response = client.post(
            "/administrateur/hebergements/modifier/1/",
            data={
                "nom_hebergement": "Capacité test",
                "adresse_hebergement": "Adresse test",
                "capacite_max": "1",
            },
        )

        assert response.status_code == 200
        with client.application.app_context():
            assert db.session.get(Hebergement, 1).capacite_max == original_capacity
    finally:
        with client.application.app_context():
            db.session.execute(
                db.delete(Affectation_Hebergement).where(
                    Affectation_Hebergement.id_groupe == 1,
                    Affectation_Hebergement.date_hebergement
                    == date(2026, 11, 17),
                )
            )
            db.session.execute(
                db.delete(Appartenir).where(Appartenir.id_membre == member_id)
            )
            db.session.delete(db.session.get(Membre, member_id))
            db.session.get(Hebergement, 1).capacite_max = original_capacity
            db.session.commit()


def test_festival_creation_rejects_invalid_date(client):
    response = client.post(
        "/administrateur/festivals/ajouter/",
        data={
            "nomfest": "Test",
            "date_debut_festival": "invalid",
            "date_fin_festival": "2026-12-01",
            "nb_billet_festival": "10",
            "prix_billet_festival": "5",
        },
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    ("path", "data"),
    [
        (
            "/administrateur/lieux/ajouter/",
            {"nom_lieu": "Test", "jauge_max": "invalid"},
        ),
        (
            "/administrateur/lieux/ajouter/",
            {"nom_lieu": "Test", "jauge_max": "-1"},
        ),
        (
            "/administrateur/hebergements/ajouter/",
            {
                "nom_hebergement": "Test",
                "adresse_hebergement": "Adresse",
                "capacite_max": "-1",
            },
        ),
        (
            "/administrateur/festivals/ajouter/",
            {
                "nomfest": "Test",
                "date_debut_festival": "2026-12-01",
                "date_fin_festival": "invalid",
                "nb_billet_festival": "10",
                "prix_billet_festival": "5",
            },
        ),
        (
            "/administrateur/festivals/ajouter/",
            {
                "nomfest": "Test",
                "date_debut_festival": "2026-12-01",
                "date_fin_festival": "2026-12-02",
                "nb_billet_festival": "-1",
                "prix_billet_festival": "5",
            },
        ),
        (
            "/administrateur/festivals/ajouter/",
            {
                "nomfest": "Test",
                "date_debut_festival": "2026-12-02",
                "date_fin_festival": "2026-12-01",
                "nb_billet_festival": "10",
                "prix_billet_festival": "5",
            },
        ),
        (
            "/administrateur/festivals/ajouter/",
            {
                "nomfest": "Test",
                "date_debut_festival": "2026-12-01",
                "date_fin_festival": "2026-12-02",
                "nb_billet_festival": "invalid",
                "prix_billet_festival": "5",
            },
        ),
        (
            "/administrateur/festivals/ajouter/",
            {
                "nomfest": "Test",
                "date_debut_festival": "2026-12-01",
                "date_fin_festival": "2026-12-02",
                "nb_billet_festival": "10",
                "prix_billet_festival": "-1",
            },
        ),
        (
            "/administrateur/festivals/ajouter/",
            {
                "nomfest": "Test",
                "date_debut_festival": "2026-12-01",
                "date_fin_festival": "2026-12-02",
                "nb_billet_festival": "10",
                "prix_billet_festival": "invalid",
            },
        ),
    ],
)
def test_administrator_creation_rejects_invalid_values(client, path, data):
    assert client.post(path, data=data).status_code == 200


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", "/administrateur/groupes/modifier/999999/"),
        ("post", "/administrateur/groupes/supprimer/999999/"),
        ("get", "/administrateur/hebergements/modifier/999999/"),
        ("post", "/administrateur/hebergements/supprimer/999999/"),
        ("get", "/administrateur/festivals/modifier/999999"),
        ("post", "/administrateur/festivals/supprimer/999999"),
        ("get", "/administrateur/lieux/modifier/999999"),
        ("post", "/administrateur/lieux/supprimer/999999"),
        ("get", "/administrateur/utilisateurs/modifier/unknown@example.com"),
        ("post", "/administrateur/utilisateurs/supprimer/unknown@example.com"),
        ("get", "/administrateur/organisateurs/modifier/unknown@example.com"),
        ("post", "/administrateur/organisateurs/supprimer/unknown@example.com"),
    ],
)
def test_administrator_unknown_records_redirect(client, method, path):
    response = getattr(client, method)(path)

    assert response.status_code == 302


@pytest.mark.parametrize(
    "path",
    [
        "/administrateur/utilisateurs/ajouter/",
        "/administrateur/organisateurs/ajouter/",
    ],
)
def test_administrator_creation_rejects_existing_email(client, path):
    response = client.post(
        path,
        data={"email_user": "user", "mdp_user": "new-password"},
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    ("path", "original_email", "updated_email", "role"),
    [
        (
            "/administrateur/utilisateurs/modifier/",
            "temporary-user-email@example.com",
            "updated-user-email@example.com",
            4,
        ),
        (
            "/administrateur/organisateurs/modifier/",
            "temporary-organizer-email@example.com",
            "updated-organizer-email@example.com",
            2,
        ),
    ],
)
def test_administrator_can_change_account_email(
    client, path, original_email, updated_email, role
):
    with client.application.app_context():
        db.session.add(
            Utilisateur(
                email_user=original_email,
                mdp_user="temporary-password",
                id_role=role,
            )
        )
        db.session.commit()

    try:
        response = client.post(
            f"{path}{original_email}",
            data={"email_user": updated_email, "mdp_user": ""},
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


@pytest.mark.parametrize(
    ("path", "email"),
    [
        (
            "/administrateur/utilisateurs/ajouter/",
            "failed-temporary-user@example.com",
        ),
        (
            "/administrateur/organisateurs/ajouter/",
            "failed-temporary-organizer@example.com",
        ),
    ],
)
def test_account_creation_rolls_back_when_commit_fails(
    client, monkeypatch, path, email
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        path,
        data={"email_user": email, "mdp_user": "temporary-password"},
    )

    assert response.status_code == 200
    with client.application.app_context():
        assert db.session.get(Utilisateur, email) is None


@pytest.mark.parametrize(
    ("path", "email"),
    [
        ("/administrateur/utilisateurs/modifier/user", "user"),
        (
            "/administrateur/organisateurs/modifier/organisateur",
            "organisateur",
        ),
    ],
)
def test_account_modification_rolls_back_when_commit_fails(
    client, monkeypatch, path, email
):
    with client.application.app_context():
        original_password = db.session.get(Utilisateur, email).mdp_user

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        path,
        data={"email_user": email, "mdp_user": "failed-temporary-password"},
    )

    assert response.status_code == 200
    with client.application.app_context():
        assert db.session.get(Utilisateur, email).mdp_user == original_password


@pytest.mark.parametrize(
    ("path", "email"),
    [
        ("/administrateur/utilisateurs/supprimer/user", "user"),
        (
            "/administrateur/organisateurs/supprimer/organisateur",
            "organisateur",
        ),
    ],
)
def test_account_remains_when_delete_commit_fails(
    client, monkeypatch, path, email
):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(path)

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Utilisateur, email) is not None


@pytest.mark.parametrize(
    "path",
    [
        "/administrateur/groupes/modifier/1/",
        "/administrateur/hebergements/modifier/1/",
        "/administrateur/festivals/modifier/1",
        "/administrateur/utilisateurs/modifier/user",
        "/administrateur/organisateurs/modifier/organisateur",
        "/administrateur/lieux/modifier/1",
    ],
)
def test_administrator_modification_rejects_empty_data(client, path):
    assert client.post(path, data={}).status_code == 200


@pytest.mark.parametrize(
    "path",
    [
        "/administrateur/groupes/modifier/1/",
        "/administrateur/hebergements/modifier/1/",
        "/administrateur/festivals/modifier/1",
        "/administrateur/utilisateurs/modifier/user",
        "/administrateur/organisateurs/modifier/organisateur",
        "/administrateur/lieux/modifier/1",
    ],
)
def test_administrator_modification_pages_are_accessible(client, path):
    assert client.get(path).status_code == 200


@pytest.mark.parametrize(
    ("path", "data"),
    [
        (
            "/administrateur/utilisateurs/modifier/user",
            {"email_user": "organisateur", "mdp_user": ""},
        ),
        (
            "/administrateur/organisateurs/modifier/organisateur",
            {"email_user": "user", "mdp_user": ""},
        ),
        (
            "/administrateur/festivals/modifier/1",
            {
                "nom_festival": "Test",
                "date_debut": "2026-12-02",
                "date_fin": "2026-12-01",
                "nb_billet_max": "10",
                "prixBillet": "5",
            },
        ),
        (
            "/administrateur/hebergements/modifier/1/",
            {
                "nom_hebergement": "Test",
                "adresse_hebergement": "Adresse",
                "capacite_max": "invalid",
            },
        ),
        (
            "/administrateur/hebergements/modifier/1/",
            {
                "nom_hebergement": "Test",
                "adresse_hebergement": "Adresse",
                "capacite_max": "-1",
            },
        ),
        (
            "/administrateur/lieux/modifier/1",
            {"nom_lieu": "Test", "jauge_max": "invalid"},
        ),
        (
            "/administrateur/festivals/modifier/1",
            {
                "nom_festival": "Test",
                "date_debut": "2026-12-01",
                "date_fin": "2026-12-02",
                "nb_billet_max": "-1",
                "prixBillet": "5",
            },
        ),
        (
            "/administrateur/festivals/modifier/1",
            {
                "nom_festival": "Test",
                "date_debut": "invalid",
                "date_fin": "2026-12-02",
                "nb_billet_max": "10",
                "prixBillet": "5",
            },
        ),
        (
            "/administrateur/festivals/modifier/1",
            {
                "nom_festival": "Test",
                "date_debut": "2026-12-01",
                "date_fin": "2026-12-02",
                "nb_billet_max": "10",
                "prixBillet": "-1",
            },
        ),
        (
            "/administrateur/lieux/modifier/1",
            {"nom_lieu": "Test", "jauge_max": "-1"},
        ),
    ],
)
def test_administrator_modification_rejects_invalid_values(client, path, data):
    assert client.post(path, data=data).status_code == 200


def test_duplicate_organizer_assignment_is_rejected(client):
    response = client.post(
        "/administrateur/attribOrganisateur/ajouter/",
        data={"id_festival": 1, "email_user": "organisateur"},
    )

    assert response.status_code == 302


def test_organizer_assignment_can_be_added_and_removed(client):
    add_response = client.post(
        "/administrateur/attribOrganisateur/ajouter/",
        data={"id_festival": 3, "email_user": "organisateur"},
    )
    assert add_response.status_code == 302

    remove_response = client.post(
        "/administrateur/attribOrganisateur/retirer/",
        data={"id_festival": 3, "email_user": "organisateur"},
    )
    assert remove_response.status_code == 302

    with client.application.app_context():
        db.session.execute(
            db.delete(Organiser).where(
                Organiser.id_festival == 3,
                Organiser.email_user == "organisateur",
            )
        )
        db.session.commit()


def test_administrator_can_assign_temporary_organizer_to_festival(client):
    email = "temporary-assigned-organizer@example.com"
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
        response = client.post(
            "/administrateur/attribOrganisateur/ajouter/",
            data={"id_festival": 3, "email_user": email},
        )
        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Organiser, (3, email)) is not None
    finally:
        with client.application.app_context():
            attribution = db.session.get(Organiser, (3, email))
            utilisateur = db.session.get(Utilisateur, email)
            if attribution is not None:
                db.session.delete(attribution)
            if utilisateur is not None:
                db.session.delete(utilisateur)
            db.session.commit()


def test_organizer_assignment_rolls_back_when_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/administrateur/attribOrganisateur/ajouter/",
        data={"id_festival": 3, "email_user": "organisateur"},
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Organiser, (3, "organisateur")) is None


def test_organizer_assignment_remains_when_removal_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/administrateur/attribOrganisateur/retirer/",
        data={"id_festival": 1, "email_user": "organisateur"},
    )

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Organiser, (1, "organisateur")) is not None


def test_accommodation_creation_rolls_back_when_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/administrateur/hebergements/ajouter/",
        data={
            "nom_hebergement": "Failed temporary accommodation",
            "adresse_hebergement": "Temporary address",
            "capacite_max": "10",
        },
    )

    assert response.status_code == 200
    with client.application.app_context():
        accommodation = db.session.execute(
            db.select(Hebergement).where(
                Hebergement.nom_hebergement == "Failed temporary accommodation"
            )
        ).scalar_one_or_none()
        assert accommodation is None


def test_accommodation_remains_when_delete_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post("/administrateur/hebergements/supprimer/1/")

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Hebergement, 1) is not None


def test_administrator_can_create_and_delete_temporary_group(client):
    group_name = "Temporary administrator group"
    response = client.post(
        "/administrateur/groupes/ajouter/",
        data={
            "nom_groupe": group_name,
            "email_groupe": "temporary-group@example.com",
            "description_groupe": "Temporary description",
            "lien_reseaux_grp": "",
            "lien_videos_grp": "",
            "photos_groupe": "",
        },
    )

    assert response.status_code == 302
    with client.application.app_context():
        group = db.session.execute(
            db.select(Groupe).where(Groupe.nom_groupe == group_name)
        ).scalar_one()
        group_id = group.id_groupe

    try:
        assert client.post(
            f"/administrateur/groupes/supprimer/{group_id}/"
        ).status_code == 302
    finally:
        with client.application.app_context():
            group = db.session.get(Groupe, group_id)
            if group is not None:
                db.session.delete(group)
                db.session.commit()


def test_group_creation_rolls_back_when_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/administrateur/groupes/ajouter/",
        data={"nom_groupe": "Failed temporary group"},
    )

    assert response.status_code == 200
    with client.application.app_context():
        group = db.session.execute(
            db.select(Groupe).where(Groupe.nom_groupe == "Failed temporary group")
        ).scalar_one_or_none()
        assert group is None


def test_group_remains_when_delete_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post("/administrateur/groupes/supprimer/1/")

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Groupe, 1) is not None


def test_group_modification_rolls_back_when_commit_fails(client, monkeypatch):
    with client.application.app_context():
        group = db.session.get(Groupe, 1)
        original = (
            group.nom_groupe,
            group.email_groupe,
            group.description_groupe,
            group.photos_groupe,
        )

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/administrateur/groupes/modifier/1/",
        data={
            "nom_groupe": "Failed group modification",
            "email_groupe": "failed@example.com",
            "description_groupe": "Failed description",
            "photos_groupe": "failed photo",
        },
    )

    assert response.status_code == 200
    with client.application.app_context():
        group = db.session.get(Groupe, 1)
        assert (
            group.nom_groupe,
            group.email_groupe,
            group.description_groupe,
            group.photos_groupe,
        ) == original


def test_administrator_can_create_and_delete_temporary_festival(client):
    festival_name = "Temporary administrator festival"
    response = client.post(
        "/administrateur/festivals/ajouter/",
        data={
            "nomfest": festival_name,
            "date_debut_festival": "2027-01-02",
            "date_fin_festival": "2027-01-03",
            "nb_billet_festival": "25",
            "prix_billet_festival": "12.50",
        },
    )

    assert response.status_code == 302
    with client.application.app_context():
        festival = db.session.execute(
            db.select(Festival).where(Festival.nom_festival == festival_name)
        ).scalar_one()
        festival_id = festival.id_festival

    try:
        assert client.post(
            f"/administrateur/festivals/supprimer/{festival_id}"
        ).status_code == 302
    finally:
        with client.application.app_context():
            festival = db.session.get(Festival, festival_id)
            if festival is not None:
                db.session.delete(festival)
                db.session.commit()


def test_festival_creation_rolls_back_when_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/administrateur/festivals/ajouter/",
        data={
            "nomfest": "Failed temporary festival",
            "date_debut_festival": "2027-01-02",
            "date_fin_festival": "2027-01-03",
            "nb_billet_festival": "25",
            "prix_billet_festival": "12.50",
        },
    )

    assert response.status_code == 200
    with client.application.app_context():
        festival = db.session.execute(
            db.select(Festival).where(
                Festival.nom_festival == "Failed temporary festival"
            )
        ).scalar_one_or_none()
        assert festival is None


def test_festival_modification_rolls_back_when_commit_fails(client, monkeypatch):
    with client.application.app_context():
        festival = db.session.get(Festival, 1)
        original = (
            festival.nom_festival,
            festival.date_debut_festival,
            festival.date_fin_festival,
            festival.nb_billet_max,
            festival.prixBillet,
        )

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/administrateur/festivals/modifier/1",
        data={
            "nom_festival": "Failed festival modification",
            "date_debut": "2026-11-17",
            "date_fin": "2026-11-20",
            "nb_billet_max": "999",
            "prixBillet": "99.99",
        },
    )

    assert response.status_code == 200
    with client.application.app_context():
        festival = db.session.get(Festival, 1)
        assert (
            festival.nom_festival,
            festival.date_debut_festival,
            festival.date_fin_festival,
            festival.nb_billet_max,
            festival.prixBillet,
        ) == original


def test_festival_remains_when_delete_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post("/administrateur/festivals/supprimer/1")

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Festival, 1) is not None


def test_administrator_can_create_a_representative_group(client):
    email = "functional-group-representative@example.com"
    with client.application.app_context():
        db.session.add(Utilisateur(email, "test-password", 4))
        db.session.commit()

    try:
        assert client.get(
            f"/administrateur/utilisateurs/ajouter-representant/{email}"
        ).status_code == 200
        invalid = client.post(
            f"/administrateur/utilisateurs/ajouter-representant/{email}",
            data={"nom_groupe": " "},
        )
        assert invalid.status_code == 200

        response = client.post(
            f"/administrateur/utilisateurs/ajouter-representant/{email}",
            data={
                "nom_groupe": "Temporary representative group",
                "email_groupe": "group@example.com",
                "description_groupe": "Temporary group",
            },
        )

        assert response.status_code == 302
        with client.application.app_context():
            user = db.session.get(Utilisateur, email)
            assert user.id_role == 3
            assert db.session.execute(
                db.select(Gerer).where(Gerer.email_user == email)
            ).scalars().first() is not None
    finally:
        with client.application.app_context():
            group_ids = db.session.execute(
                db.select(Gerer.id_groupe).where(Gerer.email_user == email)
            ).scalars().all()
            db.session.execute(db.delete(Gerer).where(Gerer.email_user == email))
            for group_id in group_ids:
                group = db.session.get(Groupe, group_id)
                if group:
                    db.session.delete(group)
            user = db.session.get(Utilisateur, email)
            if user:
                user.id_role = 4
                db.session.delete(user)
            db.session.commit()


@pytest.mark.parametrize(
    ("email", "role"),
    [
        ("missing-representative@example.com", None),
        ("functional-organizer-representative@example.com", 2),
    ],
)
def test_administrator_rejects_invalid_group_representatives(
    client, email, role
):
    if role is not None:
        with client.application.app_context():
            db.session.add(Utilisateur(email, "test-password", role))
            db.session.commit()

    try:
        response = client.get(
            f"/administrateur/utilisateurs/ajouter-representant/{email}"
        )
        assert response.status_code == 302
    finally:
        if role is not None:
            with client.application.app_context():
                user = db.session.get(Utilisateur, email)
                if user:
                    db.session.delete(user)
                    db.session.commit()


def test_deleting_last_group_restores_representative_role(client):
    email = "functional-group-owner@example.com"
    with client.application.app_context():
        user = Utilisateur(email, "test-password", 3)
        group = Groupe(None, "Temporary owned group", email, "", "", "", "")
        db.session.add_all([user, group])
        db.session.flush()
        group_id = group.id_groupe
        db.session.add(Gerer(group_id, email))
        db.session.commit()

    try:
        response = client.post(
            f"/administrateur/groupes/supprimer/{group_id}/"
        )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Groupe, group_id) is None
            assert db.session.get(Utilisateur, email).id_role == 4
    finally:
        with client.application.app_context():
            db.session.execute(db.delete(Gerer).where(Gerer.email_user == email))
            group = db.session.get(Groupe, group_id)
            if group:
                db.session.delete(group)
            user = db.session.get(Utilisateur, email)
            if user:
                db.session.delete(user)
            db.session.commit()


def test_deleting_one_of_multiple_groups_keeps_representative_role(client):
    email = "functional-multiple-groups@example.com"
    with client.application.app_context():
        user = Utilisateur(email, "test-password", 3)
        groups = [
            Groupe(None, "Temporary group one", email, "", "", "", ""),
            Groupe(None, "Temporary group two", email, "", "", "", ""),
        ]
        db.session.add(user)
        db.session.add_all(groups)
        db.session.flush()
        group_ids = [group.id_groupe for group in groups]
        db.session.add_all(Gerer(group_id, email) for group_id in group_ids)
        db.session.commit()

    try:
        response = client.post(
            f"/administrateur/groupes/supprimer/{group_ids[0]}/"
        )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Utilisateur, email).id_role == 3
            assert db.session.get(Groupe, group_ids[1]) is not None
    finally:
        with client.application.app_context():
            db.session.execute(db.delete(Gerer).where(Gerer.email_user == email))
            for group_id in group_ids:
                group = db.session.get(Groupe, group_id)
                if group:
                    db.session.delete(group)
            user = db.session.get(Utilisateur, email)
            if user:
                db.session.delete(user)
            db.session.commit()


def test_adding_representative_handles_missing_group_role(client, monkeypatch):
    from types import SimpleNamespace

    email = "functional-missing-group-role@example.com"
    with client.application.app_context():
        db.session.add(Utilisateur(email, "test-password", 4))
        db.session.commit()

    execute = db.session.execute

    def hide_group_role(statement, *args, **kwargs):
        if statement.column_descriptions[0].get("entity") is Role:
            return SimpleNamespace(scalar_one_or_none=lambda: None)
        return execute(statement, *args, **kwargs)

    try:
        with monkeypatch.context() as patch:
            patch.setattr(db.session, "execute", hide_group_role)
            response = client.post(
                f"/administrateur/utilisateurs/ajouter-representant/{email}",
                data={"nom_groupe": "Group role unavailable"},
            )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Utilisateur, email).id_role == 4
    finally:
        with client.application.app_context():
            user = db.session.get(Utilisateur, email)
            if user:
                db.session.delete(user)
            db.session.commit()


def test_adding_representative_rolls_back_on_commit_failure(client, monkeypatch):
    email = "functional-failed-group-role@example.com"
    with client.application.app_context():
        db.session.add(Utilisateur(email, "test-password", 4))
        db.session.commit()

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    try:
        with monkeypatch.context() as patch:
            patch.setattr(db.session, "commit", fail_commit)
            response = client.post(
                f"/administrateur/utilisateurs/ajouter-representant/{email}",
                data={"nom_groupe": "Failed representative group"},
            )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Utilisateur, email).id_role == 4
            assert db.session.execute(
                db.select(Gerer).where(Gerer.email_user == email)
            ).scalars().all() == []
    finally:
        with client.application.app_context():
            user = db.session.get(Utilisateur, email)
            if user:
                db.session.delete(user)
            db.session.commit()


def test_deleting_group_handles_missing_user_role(client, monkeypatch):
    from types import SimpleNamespace

    email = "functional-missing-user-role@example.com"
    with client.application.app_context():
        user = Utilisateur(email, "test-password", 3)
        group = Groupe(None, "Group with missing user role", email, "", "", "", "")
        db.session.add_all([user, group])
        db.session.flush()
        group_id = group.id_groupe
        db.session.add(Gerer(group_id, email))
        db.session.commit()

    execute = db.session.execute

    def hide_user_role(statement, *args, **kwargs):
        if statement.column_descriptions[0].get("entity") is Role:
            return SimpleNamespace(scalar_one_or_none=lambda: None)
        return execute(statement, *args, **kwargs)

    try:
        with monkeypatch.context() as patch:
            patch.setattr(db.session, "execute", hide_user_role)
            response = client.post(
                f"/administrateur/groupes/supprimer/{group_id}/"
            )

        assert response.status_code == 302
        with client.application.app_context():
            assert db.session.get(Groupe, group_id) is not None
    finally:
        with client.application.app_context():
            db.session.execute(db.delete(Gerer).where(Gerer.email_user == email))
            group = db.session.get(Groupe, group_id)
            if group:
                db.session.delete(group)
            user = db.session.get(Utilisateur, email)
            if user:
                db.session.delete(user)
            db.session.commit()


def test_place_creation_rolls_back_when_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/administrateur/lieux/ajouter/",
        data={"nom_lieu": "Failed temporary place", "jauge_max": "10"},
    )

    assert response.status_code == 200
    with client.application.app_context():
        place = db.session.execute(
            db.select(Lieu).where(Lieu.nom_lieu == "Failed temporary place")
        ).scalar_one_or_none()
        assert place is None


def test_place_modification_rolls_back_when_commit_fails(client, monkeypatch):
    with client.application.app_context():
        place = db.session.get(Lieu, 1)
        original = (place.nom_lieu, place.jauge_max)

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post(
        "/administrateur/lieux/modifier/1",
        data={"nom_lieu": "Failed place modification", "jauge_max": "99"},
    )

    assert response.status_code == 200
    with client.application.app_context():
        place = db.session.get(Lieu, 1)
        assert (place.nom_lieu, place.jauge_max) == original


def test_place_remains_when_delete_commit_fails(client, monkeypatch):
    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db.session, "commit", fail_commit)
    response = client.post("/administrateur/lieux/supprimer/1")

    assert response.status_code == 302
    with client.application.app_context():
        assert db.session.get(Lieu, 1) is not None


def test_accommodation_modification_rolls_back_when_commit_fails(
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
    response = client.post(
        "/administrateur/hebergements/modifier/1/",
        data={
            "nom_hebergement": "Failed accommodation modification",
            "adresse_hebergement": "Changed address",
            "capacite_max": "25",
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


def test_administrator_can_create_temporary_records(client):
    user_email = "temporary-admin-user@example.com"
    organizer_email = "temporary-admin-organizer@example.com"

    user_response = client.post(
        "/administrateur/utilisateurs/ajouter/",
        data={"email_user": user_email, "mdp_user": "secret"},
    )
    organizer_response = client.post(
        "/administrateur/organisateurs/ajouter/",
        data={"email_user": organizer_email, "mdp_user": "secret"},
    )
    place_response = client.post(
        "/administrateur/lieux/ajouter/",
        data={"nom_lieu": "Temporary place", "jauge_max": "10"},
    )
    accommodation_response = client.post(
        "/administrateur/hebergements/ajouter/",
        data={
            "nom_hebergement": "Temporary accommodation",
            "adresse_hebergement": "Temporary address",
            "capacite_max": "10",
        },
    )

    assert user_response.status_code == 302
    assert organizer_response.status_code == 302
    assert place_response.status_code == 302
    assert accommodation_response.status_code == 302

    with client.application.app_context():
        place = db.session.execute(
            db.select(Lieu).where(Lieu.nom_lieu == "Temporary place")
        ).scalar_one()
        accommodation = db.session.execute(
            db.select(Hebergement).where(
                Hebergement.nom_hebergement == "Temporary accommodation"
            )
        ).scalar_one()

    delete_responses = [
        client.post(f"/administrateur/utilisateurs/supprimer/{user_email}"),
        client.post(f"/administrateur/organisateurs/supprimer/{organizer_email}"),
        client.post(f"/administrateur/lieux/supprimer/{place.id_lieu}"),
        client.post(
            f"/administrateur/hebergements/supprimer/{accommodation.id_hebergement}/"
        ),
    ]
    assert all(response.status_code == 302 for response in delete_responses)

    with client.application.app_context():
        for model, column, value in (
            (Utilisateur, Utilisateur.email_user, user_email),
            (Utilisateur, Utilisateur.email_user, organizer_email),
            (Lieu, Lieu.nom_lieu, "Temporary place"),
            (Hebergement, Hebergement.nom_hebergement, "Temporary accommodation"),
        ):
            record = db.session.execute(
                db.select(model).where(column == value)
            ).scalar_one_or_none()
            if record is not None:
                db.session.delete(record)
        db.session.commit()


def test_administrator_can_modify_existing_records(client):
    with client.application.app_context():
        groupe = db.session.get(Groupe, 1)
        hebergement = db.session.get(Hebergement, 1)
        festival = db.session.get(Festival, 1)
        lieu = db.session.get(Lieu, 1)
        user = db.session.get(Utilisateur, "user")
        organizer = db.session.get(Utilisateur, "organisateur")
        original = {
            "groupe": (groupe.nom_groupe, groupe.email_groupe, groupe.description_groupe, groupe.photos_groupe, groupe.lien_reseaux_grp, groupe.lien_videos_grp),
            "hebergement": (hebergement.nom_hebergement, hebergement.adresse_hebergement, hebergement.capacite_max),
            "festival": (festival.nom_festival, festival.date_debut_festival, festival.date_fin_festival, festival.nb_billet_max, festival.prixBillet),
            "lieu": (lieu.nom_lieu, lieu.jauge_max),
            "user": user.mdp_user,
            "organizer": organizer.mdp_user,
        }

    try:
        responses = [
            client.post(
                "/administrateur/groupes/modifier/1/",
                data={
                    "nom_groupe": "Temporary group",
                    "email_groupe": "temporary@example.com",
                    "description_groupe": "Temporary description",
                    "photos_groupe": "photo",
                    "lien_reseaux_grp": "network",
                    "lien_videos_grp": "video",
                },
            ),
            client.post(
                "/administrateur/hebergements/modifier/1/",
                data={
                    "nom_hebergement": "Temporary accommodation",
                    "adresse_hebergement": "Temporary address",
                    "capacite_max": "12",
                },
            ),
            client.post(
                "/administrateur/festivals/modifier/1",
                data={
                    "nom_festival": "Temporary festival",
                    "date_debut": "2026-11-17",
                    "date_fin": "2026-11-20",
                    "nb_billet_max": "700",
                    "prixBillet": "20",
                },
            ),
            client.post(
                "/administrateur/lieux/modifier/1",
                data={"nom_lieu": "Temporary place", "jauge_max": "100"},
            ),
            client.post(
                "/administrateur/utilisateurs/modifier/user",
                data={"email_user": "user", "mdp_user": "temporary"},
            ),
            client.post(
                "/administrateur/organisateurs/modifier/organisateur",
                data={"email_user": "organisateur", "mdp_user": "temporary"},
            ),
        ]
        assert all(response.status_code == 302 for response in responses)
    finally:
        with client.application.app_context():
            groupe = db.session.get(Groupe, 1)
            groupe.nom_groupe, groupe.email_groupe, groupe.description_groupe, groupe.photos_groupe, groupe.lien_reseaux_grp, groupe.lien_videos_grp = original["groupe"]
            hebergement = db.session.get(Hebergement, 1)
            hebergement.nom_hebergement, hebergement.adresse_hebergement, hebergement.capacite_max = original["hebergement"]
            festival = db.session.get(Festival, 1)
            festival.nom_festival, festival.date_debut_festival, festival.date_fin_festival, festival.nb_billet_max, festival.prixBillet = original["festival"]
            lieu = db.session.get(Lieu, 1)
            lieu.nom_lieu, lieu.jauge_max = original["lieu"]
            db.session.get(Utilisateur, "user").mdp_user = original["user"]
            db.session.get(Utilisateur, "organisateur").mdp_user = original["organizer"]
            db.session.commit()
